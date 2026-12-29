package main

import (
	"fmt"
	"io"
	"os"
	"strconv"

	"github.com/sadracoon1776/legends/tools/mpqcodec/adpcm"
	"github.com/sadracoon1776/legends/tools/mpqcodec/huffman"
)

// Reads the Huffman payload after the MPQ 0x41 mask and writes mono PCM bytes.
func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: mpq-wave-decompress expected-output-bytes")
		os.Exit(2)
	}
	expected, err := strconv.Atoi(os.Args[1])
	if err != nil || expected <= 0 {
		fmt.Fprintln(os.Stderr, "invalid expected output length")
		os.Exit(2)
	}
	input, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	huff, err := huffman.Decompress(input, expected)
	if err != nil {
		fmt.Fprintln(os.Stderr, "Huffman:", err)
		os.Exit(1)
	}
	pcm, err := adpcm.Decompress(huff, 1)
	if err != nil {
		fmt.Fprintln(os.Stderr, "ADPCM:", err)
		os.Exit(1)
	}
	if len(pcm) != expected {
		fmt.Fprintf(os.Stderr, "decoded %d bytes, expected %d\n", len(pcm), expected)
		os.Exit(1)
	}
	if _, err := os.Stdout.Write(pcm); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
