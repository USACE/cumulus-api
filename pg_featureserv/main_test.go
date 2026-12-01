package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestHealthAndRetiredEndpoints(t *testing.T) {
	for _, tc := range []struct {
		method string
		path   string
		status int
	}{
		{http.MethodGet, "/", http.StatusOK},
		{http.MethodGet, "/health", http.StatusOK},
		{http.MethodHead, "/healthz", http.StatusOK},
		{http.MethodGet, "/features/", http.StatusOK},
		{http.MethodHead, "/features/", http.StatusOK},
		{http.MethodPost, "/features/", http.StatusMethodNotAllowed},
		{http.MethodPost, "/health", http.StatusMethodNotAllowed},
		{http.MethodGet, "/features", http.StatusGone},
		{http.MethodGet, "/features/collections", http.StatusGone},
		{http.MethodGet, "/collections", http.StatusGone},
		{http.MethodGet, "/unknown", http.StatusGone},
	} {
		t.Run(tc.method+tc.path, func(t *testing.T) {
			recorder := httptest.NewRecorder()
			handler(recorder, httptest.NewRequest(tc.method, tc.path, nil))
			if recorder.Code != tc.status {
				t.Fatalf("got status %d, want %d", recorder.Code, tc.status)
			}
		})
	}
}
