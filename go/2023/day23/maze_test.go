package day23

import (
	"github.com/stretchr/testify/assert"
	"testing"
)

func TestCoordSet(t *testing.T) {
	cs := CoordSet{rows: 141, cols: 141}
	assert.Equal(t, 0, cs.Len())

	cs.Add(Coord{0, 0})
	cs.Add(Coord{0, 1})
	cs.Add(Coord{0, 2})
	assert.Equal(t, 3, cs.Len())
	cs.Add(Coord{0, 2})
	assert.Equal(t, 3, cs.Len())

	cs2 := CoordSet{rows: 141, cols: 141}
	cs2.Add(Coord{0, 0})
	cs2.Add(Coord{0, 1})
	cs2.Add(Coord{0, 2})
	cs2.Add(Coord{25, 36})
	assert.True(t, cs2.Contains(Coord{0, 0}))
	assert.True(t, cs2.Contains(Coord{25, 36}))
	assert.False(t, cs2.Contains(Coord{26, 35}))

	cs.Update(cs2)
	assert.Equal(t, 4, cs.Len())
	assert.Equal(t, 4, cs2.Len())
	assert.True(t, cs.Contains(Coord{0, 0}))
	assert.True(t, cs.Contains(Coord{25, 36}))
	assert.False(t, cs.Contains(Coord{26, 35}))

	cs.Subtract(cs2)
	assert.Equal(t, 0, cs.Len())
	assert.Equal(t, 4, cs2.Len())
}
