from collections import OrderedDict
import requests
import fnmatch
import re
import streamlit as st
import pandas as pd
import numpy as np

def extract_sort_key(item):
    name = item['name']
    
    # Regex to capture: major, minor, patch, year, month, day, hour, minute, second, and optional sub-second tiebreaker
    # pattern = r'(\d+)\.(\d+)\.(\d+)\.(\d{4})\.(\d{2})\.(\d{2})_(\d{2}):(\d{2}):(\d{2})(?::(\d+))?'
    # pattern = r'(\d+)\.(\d+)\.(\d+)\.(\d{4})\.(\d{2})\.(\d{2})(?:_(\d{2}):(\d{2}):(\d{2})(?::(\d+))?)?'
    pattern = r'(\d+)\.(\d+)\.(\d+)(?:\.(\d{4})\.(\d{2})\.(\d{2}))?(?:_(\d{2}):(\d{2}):(\d{2})(?::(\d+))?)?'
    match = re.search(pattern, name)
    
    if match:
        # Convert all matched string segments into integers for numeric sorting 
        # Missing optional groups (like the sub-second) become 0
        return tuple(int(x) if x is not None else 0 for x in match.groups())
    
    # Fallback for unexpected formats
    return ()

URL="http://api-backend:9000"
def getServers():
    resp = requests.get(f"{URL}/servers")
    return resp.json()

def getEntries(date):
    resp = requests.get(f"{URL}/entries/{date}")
    return resp.json()

def getRuns(date, serverID):
    print(f"{URL}/runs/{date}/{serverID}")
    resp = requests.get(f"{URL}/runs/{date}/{serverID}")
    return resp.json()

def loadData(server):
    print(f"{URL}/loadData/{server}")
    resp = requests.post(f"{URL}/loadData/{server}")


servers = getServers()
server_names = [] 
for elem in servers:
    server_names.append(elem["name"])

selected_servers = st.multiselect("Choose severs", server_names, default=["oscip05"])
if st.button("Load jsons"):
    for s in selected_servers:
        loadData(s)

entry_lists = []

for s in selected_servers:
    res = getEntries(s)

    res.sort(key=lambda x: x["date"], reverse=True)
    entry_lists.append(res)

selected_dates_per_server = []
selected_serverID_per_server = []
for i in range(len(selected_servers)):
    date_list = []
    server_list = []
    for elem in entry_lists[i]:
        date_list.append(elem["date"])
        server_list.append(elem["server"])

    selected_dates = st.multiselect(f"Choose Dates for servers:{server_names[i]}", date_list)
    selected_dates_per_server.append(selected_dates)
    selected_serverID_per_server.append(server_list)

choices = []
sel_choice = []
for i in range(len(selected_dates_per_server)):
    serverName = selected_servers[i]
    st.info(f"For server{serverName}")
    for j in range(len(selected_dates_per_server[i])):
        st.info(f"For and date{selected_dates_per_server[i][j]}")
        data = getRuns(selected_dates_per_server[i][j], selected_serverID_per_server[i][j])
        if len(data) > 0:
            if fnmatch.fnmatch(data[0]["name"], "*.*.*gcc*"):
                # Sort the array
                data = sorted(
                    data,
                    key=extract_sort_key
                )
                st.info("sorted")
            else:
                st.info(data[0]["name"])
        if len(choices) == 0:
            for k in data[0].keys():
                if k == "name":
                    continue
                choices.append(k)

            sel_choice = st.multiselect(f"What do you want to show:", choices, default=["overall"])

        raw_df = {
            "names": [run["name"] for run in data],
        }
        for s in sel_choice:
            raw_df[s] = [run[s] for run in data]

        X = [run["overall"] for run in data]
        df = pd.DataFrame(raw_df)
        df["names"] = pd.Categorical(df["names"], categories=df["names"].tolist(), ordered=True)
        line, bar, types = st.tabs(["line", "bar", "types"])
        line.line_chart(df, x="names")
        bar.bar_chart(df, x="names", stack=False)
        df_types = df.set_index("names").T.rename_axis("type").reset_index()
        df_types.columns = df_types.columns.astype(str)
        types.bar_chart(df_types, x="type", stack=False)
