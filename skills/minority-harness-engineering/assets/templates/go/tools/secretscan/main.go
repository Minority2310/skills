package main

import (
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

var patterns = []struct {
	re    *regexp.Regexp
	label string
}{
	{regexp.MustCompile(`AKIA[0-9A-Z]{16}`), "AWS access key"},
	{regexp.MustCompile(`-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----`), "private key"},
	{regexp.MustCompile(`(?i)api[_-]?key\s*[:=]\s*["'][A-Za-z0-9_-]{16,}["']`), "hardcoded api key"},
	{regexp.MustCompile(`(?i)secret\s*[:=]\s*["'][A-Za-z0-9_-]{16,}["']`), "hardcoded secret"},
}

var skipDirs = map[string]bool{
	".git": true, "node_modules": true, "dist": true, ".venv": true, "vendor": true,
}

func main() {
	failed := false
	err := filepath.Walk(".", func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		if info.IsDir() {
			if skipDirs[info.Name()] {
				return filepath.SkipDir
			}
			return nil
		}
		if !strings.HasSuffix(path, ".go") && !strings.HasSuffix(path, ".mod") && !strings.HasSuffix(path, ".yaml") && !strings.HasSuffix(path, ".yml") {
			return nil
		}
		content, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		for number, line := range strings.Split(string(content), "\n") {
			for _, pattern := range patterns {
				if pattern.re.MatchString(line) {
					fmt.Fprintf(os.Stderr, "%s:%d: %s\n", path, number+1, pattern.label)
					failed = true
				}
			}
		}
		return nil
	})
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if failed {
		os.Exit(1)
	}
	fmt.Println("secret scan passed")
}
