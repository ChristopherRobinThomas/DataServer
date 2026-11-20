package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"strconv"
)

func listServers(w http.ResponseWriter, req *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	servers := getServers()

	err := json.NewEncoder(w).Encode(servers)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
}

func listEntries(w http.ResponseWriter, req *http.Request) {
	name := req.PathValue("name")
	id, err := getServerByName(name)
	if err != nil {
		log.Fatalf("%v", err)
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	entries := getEntriesByServer(id)
	err = json.NewEncoder(w).Encode(entries)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
}

func listRuns(w http.ResponseWriter, req *http.Request) {
	server, err := strconv.Atoi(req.PathValue("server"))
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
	}

	date := req.PathValue("date")
	entry, err := getEntryIdByDate(date, server)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
	}
	runs := getRunsByEntry(entry)

	err = json.NewEncoder(w).Encode(runs)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
}

func loadData(w http.ResponseWriter, req *http.Request) {
	fmt.Println(fmt.Sprintf("/app/src/data/%s.json", req.PathValue("server")))
	err := jsonReader(fmt.Sprintf("/app/src/data/%s.json", req.PathValue("server")), req.PathValue("server"))

	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
	}
	w.WriteHeader(http.StatusOK)
}
