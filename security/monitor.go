package main

import (
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"
)

var required = []string{
	"Content-Security-Policy",
	"Strict-Transport-Security",
	"X-Content-Type-Options",
	"Referrer-Policy",
	"Permissions-Policy",
}

func main() {
	target := strings.TrimSpace(os.Getenv("TARGET_URL"))
	if target == "" {
		target = "https://dukuncheat.biz.id/"
	}

	client := &http.Client{Timeout: 15 * time.Second}
	req, err := http.NewRequest(http.MethodGet, target, nil)
	if err != nil {
		fmt.Fprintln(os.Stderr, "invalid target URL:", err)
		os.Exit(2)
	}
	req.Header.Set("User-Agent", "NOVASTRIA-Security-Monitor/1.0")

	resp, err := client.Do(req)
	if err != nil {
		fmt.Fprintln(os.Stderr, "website check failed:", err)
		os.Exit(2)
	}
	defer resp.Body.Close()

	fmt.Printf("Target: %s\nHTTP status: %s\n", target, resp.Status)
	missing := 0
	for _, name := range required {
		if strings.TrimSpace(resp.Header.Get(name)) == "" {
			fmt.Printf("WARNING: %s is not configured on the live host\n", name)
			missing++
		} else {
			fmt.Printf("OK: %s\n", name)
		}
	}
	fmt.Printf("Missing security headers: %d/%d\n", missing, len(required))
	if missing > 0 {
		fmt.Println("Advisory result: review hosting configuration; this audit does not block CI.")
	} else {
		fmt.Println("All required security headers are present.")
	}
}
