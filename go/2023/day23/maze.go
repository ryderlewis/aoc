package day23

import "math/bits"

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

func (s *CoordSet) Update(o CoordSet) {
	for i := range s.coords {
		s.coords[i] |= o.coords[i]
	}
}

func (s *CoordSet) Subtract(o CoordSet) {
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

	cache map[cacheKey]int
}

type cacheKey struct {
	pos       Coord
	unvisited CoordSet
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
	}

	for row, line := range data {
		for col, char := range line {
			switch char {
			case '.', '<', '>', 'v', '^':
				m.Grid.Add(Coord{uint8(row), uint8(col)})
			}
		}
	}
	return m
}

func (m *Maze) MaxLen(pos Coord, unvisited CoordSet) (maxLen int) {
	// some cache / memoization bookkeeping
	key := cacheKey{pos, unvisited}
	if v, ok := m.cache[key]; ok {
		return v
	}
	defer func() {
		m.cache[key] = maxLen
	}()

	// now do the thing
	return -1
}
