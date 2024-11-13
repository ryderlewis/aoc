package day23

import "fmt"

func Part2() int {
	m1 := NewMaze(sampleData())
	fmt.Printf("m1=%d\n", m1.Solve())

	m2 := NewMaze(realData())
	return m2.Solve()
}
