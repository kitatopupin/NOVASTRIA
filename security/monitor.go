package main

import (
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"
)

var required = []string{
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
		fmt.Fprintln(os.Stderr, "WARNING: invalid target URL:", err)
		os.Exit(2)
	}
	req.Header.Set("User-Agent", "NOVASTRIA-Security-Monitor/1.1")

	resp, err := client.Do(req)
	if err != nil {
		fmt.Fprintln(os.Stderr, "WARNING: live header check could not reach the website:", err)
		fmt.Println("Advisory result: no production configuration was changed; retry the check later.")
		return
	}
	defer resp.Body.Close()

	fmt.Printf("Target: %s\nHTTP status: %s\n", target, resp.Status)

	if strings.TrimSpace(resp.Header.Get("Content-Security-Policy")) != "" {
		fmt.Println("OK: Content-Security-Policy (enforced)")
	} else if strings.TrimSpace(resp.Header.Get("Content-Security-Policy-Report-Only")) != "" {
		fmt.Println("INFO: Content-Security-Policy-Report-Only is present; policy is report-only, not enforced")
	} else {
		fmt.Println("WARNING: neither Content-Security-Policy nor Content-Security-Policy-Report-Only is present")
	}

	missing := 0
	for _, name := range required {
		if strings.TrimSpace(resp.Header.Get(name)) == "" {
			fmt.Printf("WARNING: %s is not configured on the live host\n", name)
			missing++
		} else {
			fmt.Printf("OK: %s\n", name)
		}
	}
	fmt.Printf("Missing required security headers: %d/%d\n", missing, len(required))
	fmt.Println("Advisory check only: header findings do not block deployment or change hosting settings.")
}
