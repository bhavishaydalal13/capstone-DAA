from flask import Flask,render_template,request
import heapq
import time
import random

app=Flask(__name__)

def merge_sort_parcels(parcels):
    if len(parcels)<=1:
        return parcels
    mid=len(parcels)//2
    left=merge_sort_parcels(parcels[:mid])
    right=merge_sort_parcels(parcels[mid:])
    merged=[]
    i=j=0
    while i<len(left) and j<len(right):
        if(left[i]["priority"],left[i]["deadline"])<=(right[j]["priority"],right[j]["deadline"]):
            merged.append(left[i])
            i+=1
        else:
            merged.append(right[j])
            j+=1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def knapsack_dp(parcels,capacity):
    n=len(parcels)
    cap=int(capacity)
    dp=[[0]*(cap+1) for _ in range(n+1)]
    for i in range(1,n+1):
        w=int(parcels[i-1]["weight"])
        v=int(parcels[i-1]["value"])
        for c in range(cap+1):
            if w<=c:
                dp[i][c]=max(dp[i-1][c],dp[i-1][c-w]+v)
            else:
                dp[i][c]=dp[i-1][c]
    selected=[]
    res=dp[n][cap]
    c=cap
    for i in range(n,0,-1):
        if res<=0:
            break
        if res==dp[i-1][c]:
            continue
        selected.append(parcels[i-1])
        res-=int(parcels[i-1]["value"])
        c-=int(parcels[i-1]["weight"])
    selected.reverse()
    total_weight=sum(int(p["weight"]) for p in selected)
    return selected,dp[n][cap],total_weight

def dijkstra(graph,start):
    dist={node:float("inf") for node in graph}
    prev={node:None for node in graph}
    dist[start]=0
    pq=[(0,start)]
    while pq:
        d,u=heapq.heappop(pq)
        if d>dist[u]:
            continue
        for v,w in graph[u].items():
            nd=d+w
            if nd<dist[v]:
                dist[v]=nd
                prev[v]=u
                heapq.heappush(pq,(nd,v))
    return dist,prev

def reconstruct_path(prev,start,end):
    path=[]
    curr=end
    while curr is not None:
        path.append(curr)
        if curr==start:
            break
        curr=prev.get(curr)
    path.reverse()
    if not path or path[0]!=start:
        return []
    return path

def nearest_neighbor_tsp(graph,start,targets):
    unvisited=set(t for t in targets if t in graph and t!=start)
    curr=start
    route=[start]
    total_cost=0
    legs=[]
    while unvisited:
        dist,_=dijkstra(graph,curr)
        nearest=None
        best_d=float("inf")
        for t in unvisited:
            if dist[t]<best_d:
                best_d=dist[t]
                nearest=t
        if nearest is None or best_d==float("inf"):
            break
        _,prev=dijkstra(graph,curr)
        leg_path=reconstruct_path(prev,curr,nearest)
        legs.append({"from":curr,"to":nearest,"distance":round(best_d,2),"path":" -> ".join(leg_path)})
        total_cost+=best_d
        route.append(nearest)
        unvisited.remove(nearest)
        curr=nearest
    if curr!=start and start in graph:
        dist,prev=dijkstra(graph,curr)
        if dist[start]<float("inf"):
            leg_path=reconstruct_path(prev,curr,start)
            legs.append({"from":curr,"to":start,"distance":round(dist[start],2),"path":" -> ".join(leg_path)})
            total_cost+=dist[start]
            route.append(start)
    return route,legs,round(total_cost,2)

def run_benchmark(sizes):
    results=[]
    for sz in sizes:
        sample_parcels=[]
        for k in range(sz):
            sample_parcels.append({"id":"P"+str(k+1),"dest":"N"+str((k%6)+1),"priority":random.randint(1,5),"deadline":random.randint(1,12),"weight":random.randint(1,10),"value":random.randint(10,100)})
        nodes=["Depot"]+[f"N{i}" for i in range(1,7)]
        g={u:{} for u in nodes}
        for i in range(len(nodes)):
            for j in range(i+1,len(nodes)):
                if random.random()<0.75:
                    w=random.randint(2,20)
                    g[nodes[i]][nodes[j]]=w
                    g[nodes[j]][nodes[i]]=w
        for i in range(1,len(nodes)):
            if not g["Depot"]:
                g["Depot"][nodes[i]]=5
                g[nodes[i]]["Depot"]=5
        t0=time.perf_counter()
        _s=merge_sort_parcels(sample_parcels)
        t1=time.perf_counter()
        _sel,_val,_wt=knapsack_dp(_s,min(25,sz*3))
        t2=time.perf_counter()
        targets=[p["dest"] for p in _sel]
        targets=[p["dest"] for p in _sel]
        _rt,_lg,_tc=nearest_neighbor_tsp(g,"Depot",targets)
        t3=time.perf_counter()
        results.append({"size":sz,"sort_ms":round((t1-t0)*1000,3),"knapsack_ms":round((t2-t1)*1000,3),"route_ms":round((t3-t2)*1000,3),"total_ms":round((t3-t0)*1000,3)})
    return results

DEFAULT_PARCELS=[
    {"id":"P1","dest":"HubA","priority":1,"deadline":2,"weight":4,"value":50},
    {"id":"P2","dest":"HubB","priority":2,"deadline":4,"weight":5,"value":70},
    {"id":"P3","dest":"HubC","priority":1,"deadline":3,"weight":3,"value":40},
    {"id":"P4","dest":"HubD","priority":3,"deadline":6,"weight":7,"value":90},
    {"id":"P5","dest":"HubB","priority":2,"deadline":5,"weight":2,"value":30}
]

DEFAULT_EDGES=[
    {"u":"Depot","v":"HubA","w":4},
    {"u":"Depot","v":"HubC","w":6},
    {"u":"HubA","v":"HubB","w":5},
    {"u":"HubA","v":"HubC","w":2},
    {"u":"HubB","v":"HubD","w":7},
    {"u":"HubC","v":"HubD","w":8},
    {"u":"HubB","v":"HubC","w":3}
]

def parse_parcels(raw_text):
    parcels=[]
    for line in raw_text.strip().splitlines():
        line=line.strip()
        if not line:
            continue
        parts=[x.strip() for x in line.split(",")]
        if len(parts)>=6:
            parcels.append({"id":parts[0],"dest":parts[1],"priority":int(parts[2]),"deadline":int(parts[3]),"weight":int(parts[4]),"value":int(parts[5])})
    return parcels

def parse_edges(raw_text):
    edges=[]
    graph={}
    for line in raw_text.strip().splitlines():
        line=line.strip()
        if not line:
            continue
        parts=[x.strip() for x in line.split(",")]
        if len(parts)>=3:
            u,v,w=parts[0],parts[1],float(parts[2])
            edges.append({"u":u,"v":v,"w":w})
            graph.setdefault(u,{})[v]=w
            graph.setdefault(v,{})[u]=w
    return edges,graph

@app.route("/",methods=["GET","POST"])
def index():
    default_parcel_str="\n".join([f"{p['id']},{p['dest']},{p['priority']},{p['deadline']},{p['weight']},{p['value']}" for p in DEFAULT_PARCELS])
    default_edge_str="\n".join([f"{e['u']},{e['v']},{e['w']}" for e in DEFAULT_EDGES])
    parcel_input=default_parcel_str
    edge_input=default_edge_str
    capacity=12
    depot="Depot"
    error_msg=""
    if request.method=="POST":
        parcel_input=request.form.get("parcels",default_parcel_str)
        edge_input=request.form.get("edges",default_edge_str)
        depot=request.form.get("depot","Depot").strip() or "Depot"
        try:
            capacity=int(request.form.get("capacity","12"))
            if capacity<1:
                capacity=12
        except ValueError:
            capacity=12
    try:
        parcels=parse_parcels(parcel_input)
        edges,graph=parse_edges(edge_input)
        if not parcels:
            parcels=DEFAULT_PARCELS
        if not graph:
            edges,graph=parse_edges(default_edge_str)
        if depot not in graph:
            graph.setdefault(depot,{})
        t0=time.perf_counter()
        sorted_parcels=merge_sort_parcels(parcels)
        t1=time.perf_counter()
        selected_parcels,max_value,used_weight=knapsack_dp(sorted_parcels,capacity)
        t2=time.perf_counter()
        targets=[p["dest"] for p in selected_parcels]
        route,legs,total_distance=nearest_neighbor_tsp(graph,depot,targets)
        t3=time.perf_counter()
        timings={"sort_ms":round((t1-t0)*1000,3),"knapsack_ms":round((t2-t1)*1000,3),"route_ms":round((t3-t2)*1000,3),"total_ms":round((t3-t0)*1000,3)}
        benchmarks=run_benchmark([5,15,30])
    except Exception as exc:
        error_msg=str(exc)
        sorted_parcels=[]
        selected_parcels=[]
        max_value=0
        used_weight=0
        route=[]
        legs=[]
        total_distance=0
        timings={"sort_ms":0,"knapsack_ms":0,"route_ms":0,"total_ms":0}
        benchmarks=[]
        edges=[]
    return render_template("index.html",parcel_input=parcel_input,edge_input=edge_input,capacity=capacity,depot=depot,sorted_parcels=sorted_parcels,selected_parcels=selected_parcels,max_value=max_value,used_weight=used_weight,route=route,legs=legs,total_distance=total_distance,timings=timings,benchmarks=benchmarks,edges=edges,error_msg=error_msg)

if __name__=="__main__":
    app.run(debug=True,host="127.0.0.1",port=5000)
