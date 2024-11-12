package day23

import "fmt"

func Part2() int {
	m1 := NewMaze(sampleData())
	fmt.Printf("m1=%#v\n", m1)
	m2 := NewMaze(realData())
	fmt.Printf("m2=%#v\n", m2)
	return m2.Grid.Len()
}
