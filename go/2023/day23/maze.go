package day23

import (
	"fmt"
	"math/bits"
	"math/rand"
)

type CoordSet struct {
	coords [311]uint64
	rows   uint8
	cols   uint8
}

func (s *CoordSet) Add(c Coord) {
	s.setBit(s.bitOffset(c))
}

func (s *CoordSet) Remove(c Coord) {
	s.clearBit(s.bitOffset(c))
}

func (s *CoordSet) Contains(c Coord) bool {
	return s.isSet(s.bitOffset(c))
}

func (s *CoordSet) Update(o *CoordSet) {
	for i := range s.coords {
		s.coords[i] |= o.coords[i]
	}
}

func (s *CoordSet) Subtract(o *CoordSet) {
	for i := range s.coords {
		s.coords[i] &= ^o.coords[i]
	}
}

func (s *CoordSet) Len() int {
	l := 0
	for _, v := range s.coords {
		l += bits.OnesCount64(v)
	}
	return l
}

func (s *CoordSet) bitOffset(c Coord) int {
	return int(c.Row)*int(s.cols) + int(c.Col)
}

func (s *CoordSet) setBit(bitOffset int) {
	idx := bitOffset / 64
	bit := bitOffset % 64
	s.coords[idx] |= 1 << bit
}

func (s *CoordSet) clearBit(bitOffset int) {
	idx := bitOffset / 64
	bit := bitOffset % 64
	s.coords[idx] &= ^(1 << bit)
}

func (s *CoordSet) isSet(bitOffset int) bool {
	idx := bitOffset / 64
	bit := bitOffset % 64
	return s.coords[idx]&(1<<bit) != 0
}

type Coord struct {
	Row uint8
	Col uint8
}

type Maze struct {
	RowCount uint8
	ColCount uint8
	Start    Coord
	End      Coord
	Grid     CoordSet

	maxSteps    int
	cache       map[cacheKey]cacheVal
	hitCount    int64
	accessCount int64
	pruneCount  int64
	pruneHits   int64
}

type cacheKey struct {
	pos       Coord
	unvisited CoordSet
}

type cacheVal struct {
	steps   int
	reached bool
}

func NewMaze(data []string) *Maze {
	rowCount := uint8(len(data))
	colCount := uint8(len(data[0]))

	m := &Maze{
		RowCount: rowCount,
		ColCount: colCount,
		Start:    Coord{0, 1},
		End:      Coord{rowCount - 1, colCount - 2},
		Grid:     CoordSet{rows: rowCount, cols: colCount},
		cache:    make(map[cacheKey]cacheVal),
	}

	for row, line := range data {
		for col, char := range line {
			switch char {
			case '.', '<', '>', 'v', '^':
				m.Grid.Add(Coord{uint8(row), uint8(col)})
			}
		}
	}
	m.Grid.Remove(m.Start)
	return m
}

func (m *Maze) Solve() int {
	m.maxSteps = 0
	m.cache = make(map[cacheKey]cacheVal)
	m.hitCount = 0
	m.accessCount = 0
	if l, reached := m.maxLen(m.Start, m.Grid, 0); reached {
		return l
	}
	return -1
}

func (m *Maze) maxLen(pos Coord, unvisited CoordSet, stepCount int) (maxLen int, reached bool) {
	if pos == m.End {
		if stepCount > m.maxSteps {
			fmt.Printf("So far %d\n", stepCount)
			m.maxSteps = stepCount
		}
		return 0, true
	}

	// some cache / memoization bookkeeping
	key := cacheKey{pos, unvisited}
	m.accessCount++
	if m.accessCount%1_000_000 == 0 {
		defer m.printCache()
	}
	if v, ok := m.cache[key]; ok {
		m.hitCount++
		return v.steps, v.reached
	}
	defer func() {
		// m.cache[key] = cacheVal{steps: maxLen, reached: reached}
	}()

	// now check to see what the next steps could be, based on what
	// hasn't been visited yet.
	nextSteps := make([]Coord, 0, 4)
	for _, d := range []struct{ r, c uint8 }{
		{1, 0},
		{255, 0},
		{0, 1},
		{0, 255},
	} {
		nextCoord := Coord{pos.Row + d.r, pos.Col + d.c}
		if nextCoord.Row >= m.RowCount || nextCoord.Col >= m.ColCount {
			continue
		}
		if unvisited.Contains(nextCoord) {
			nextSteps = append(nextSteps, nextCoord)
		}
	}
	if len(nextSteps) > 1 {
		rand.Shuffle(len(nextSteps), func(i, j int) {
			nextSteps[i], nextSteps[j] = nextSteps[j], nextSteps[i]
		})
	}

	maxLen = 0
	reached = false
	for i, step := range nextSteps {
		// short circuit any paths that can't reach the destination
		nextUnvisited := unvisited
		nextUnvisited.Remove(step)
		if len(nextSteps) > 1 {
			for j, step2 := range nextSteps {
				if i == j {
					continue
				}
				m.pruneDeadEnds(step2, &nextUnvisited)
			}
		}
		if l, r := m.maxLen(step, nextUnvisited, stepCount+1); r && l+1 > maxLen {
			maxLen = l + 1
			reached = true
		}
	}

	return maxLen, reached
}

func (m *Maze) pruneDeadEnds(pos Coord, unvisited *CoordSet) {
	// start with pos, building coordinates as it goes
	// if the maze end is reached, then bail. but if all paths are exhausted,
	// prune everything visited from pos.
	m.pruneCount++
	seen := CoordSet{rows: m.RowCount, cols: m.ColCount}
	toSee := []Coord{pos}
	for len(toSee) > 0 {
		pos = toSee[len(toSee)-1]
		if pos == m.End {
			return
		}
		seen.Add(pos)
		toSee = toSee[:len(toSee)-1]

		for _, d := range []struct{ r, c uint8 }{
			{1, 0},
			{255, 0},
			{0, 1},
			{0, 255},
		} {
			nextPos := Coord{pos.Row + d.r, pos.Col + d.c}
			if nextPos.Row >= m.RowCount || nextPos.Col >= m.ColCount {
				continue
			}
			if unvisited.Contains(nextPos) && !seen.Contains(nextPos) {
				toSee = append(toSee, nextPos)
			}
		}
	}

	m.pruneHits++
	unvisited.Subtract(&seen)
}

func (m *Maze) printCache() {
	fmt.Printf("accessCount=%d, hitCount=%d, hitPercent=%0.3f, size=%d, pruneCount=%d, pruneHits=%d, maxSteps=%d\n",
		m.accessCount, m.hitCount, float64(m.hitCount)/float64(m.accessCount)*100.0, len(m.cache),
		m.pruneCount, m.pruneHits, m.maxSteps)
}
