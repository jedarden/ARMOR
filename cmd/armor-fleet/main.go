// Package main implements the armor-fleet command.
package main

import (
	"flag"
	"fmt"
	"os"
)

type rejectedFlag struct {
	set bool
}

func (f *rejectedFlag) String() string { return "" }

func (f *rejectedFlag) Set(string) error {
	f.set = true
	return nil
}

// The command line is registered at package level, not inside main, so the
// registry is static: the CLI-reference smoke tests (cli_reference_test.go)
// read exactly these flags against docs/companion-cli-reference.md.
var (
	targetsFile  = flag.String("targets", "", "Path to targets YAML file")
	listen       = flag.String("listen", ":8080", "Address to listen on")
	pollInterval = flag.Int("interval", 60, "Poll interval in seconds")
	// Registered but rejected for compatibility with stale invocations. The
	// fleet console polls in-cluster admin Services and never uses a token.
	legacyTokenFlag rejectedFlag
)

func init() {
	flag.Var(&legacyTokenFlag, "seam-token", "REJECTED: direct admin-Service polling does not use a bearer token")
}

func main() {
	flag.Parse()

	if legacyTokenFlag.set {
		fmt.Fprintf(os.Stderr, "Error: -seam-token is no longer supported: armor-fleet polls ARMOR admin Services directly without a bearer token\n")
		os.Exit(2)
	}

	if *targetsFile == "" {
		fmt.Fprintf(os.Stderr, "Error: -targets flag is required\n")
		fmt.Fprintf(os.Stderr, "Usage: armor-fleet -targets <file> [-listen <addr>] [-interval <seconds>]\n")
		os.Exit(2)
	}

	// Load targets
	targets, err := LoadTargets(*targetsFile)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error loading targets: %v\n", err)
		os.Exit(1)
	}

	if len(targets) == 0 {
		fmt.Fprintf(os.Stderr, "Error: no targets found in %s\n", *targetsFile)
		os.Exit(1)
	}

	fmt.Fprintf(os.Stderr, "Loaded %d targets from %s\n", len(targets), *targetsFile)

	// Create and start fleet monitor
	monitor := NewFleetMonitor(targets, *pollInterval)
	monitor.Start()

	// Start HTTP server
	server := NewServer(monitor, *listen)
	fmt.Fprintf(os.Stderr, "Starting fleet server on %s\n", *listen)
	if err := server.Run(); err != nil {
		fmt.Fprintf(os.Stderr, "Server error: %v\n", err)
		os.Exit(1)
	}
}
