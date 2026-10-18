package main

import (
    "fmt"
    "os"
)

func main() {
    if len(os.Args) != 3 || (os.Args[1] != "1" && os.Args[1] != "2") {
        fmt.Fprintln(os.Stderr, "usage: day@DAY@ PART INPUT")
        os.Exit(2)
    }
    input, err := os.ReadFile(os.Args[2])
    if err != nil {
        fmt.Fprintln(os.Stderr, err)
        os.Exit(1)
    }
    _ = input
    fmt.Fprintln(os.Stderr, "Write day @DAY@ part " + os.Args[1] + " by hand")
    os.Exit(2)
}
