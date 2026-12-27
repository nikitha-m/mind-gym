package main

import (
	"fmt"
	"io"
	"net/http"
)

func main() {
	http.HandleFunc("/webhook", func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.ReadAll(r.Body)
		fmt.Printf("received: %s\n", body)
		w.WriteHeader(http.StatusOK)
	})
	if err := http.ListenAndServe(":8081", nil); err != nil {
		panic(err)
	}
}
