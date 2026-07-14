import pandas as pd

def run_fcfs(processes):
    """
    processes: List of dicts, e.g., [{'id': 'P1', 'arrival': 0, 'burst': 5}]
    """
    # Sort processes by arrival time
    processes = sorted(processes, key=lambda x: x['arrival'])
    
    current_time = 0
    gantt_history = []  # Tracks tuples of (process_id, start_time, end_time)
    results = []

    for p in processes:
        if current_time < p['arrival']:
            current_time = p['arrival']
            
        start_time = current_time
        current_time += p['burst']
        end_time = current_time
        
        gantt_history.append((p['id'], start_time, end_time))
        
        tat = end_time - p['arrival']
        wt = tat - p['burst']
        
        results.append({
            'Process': p['id'],
            'Arrival Time': p['arrival'],
            'Burst Time': p['burst'],
            'Completion Time': end_time,
            'Turnaround Time': tat,
            'Waiting Time': wt
            # Fix column styling for visual output
        })
        
    return pd.DataFrame(results), gantt_history


def run_round_robin(processes, quantum):
    """
    processes: List of dicts, e.g., [{'id': 'P1', 'arrival': 0, 'burst': 5}]
    quantum: int, time slice
    """
    # Sort by arrival initially
    processes = sorted(processes, key=lambda x: x['arrival'])
    
    rem_burst = {p['id']: p['burst'] for p in processes}
    arrival_time = {p['id']: p['arrival'] for p in processes}
    burst_time = {p['id']: p['burst'] for p in processes}
    
    ready_queue = []
    current_time = 0
    gantt_history = []
    completed = 0
    n = len(processes)
    
    # Track which processes have entered the queue
    visited = {p['id']: False for p in processes}
    
    # Push the first process that arrives
    for p in processes:
        if p['arrival'] <= current_time:
            ready_queue.append(p['id'])
            visited[p['id']] = True
            
    results = {}

    while completed < n:
        if not ready_queue:
            # If queue is empty, advance time to the next arriving process
            unvisited = [p for p in processes if not visited[p['id']]]
            if unvisited:
                current_time = unvisited[0]['arrival']
                for p in processes:
                    if p['arrival'] <= current_time and not visited[p['id']]:
                        ready_queue.append(p['id'])
                        visited[p['id']] = True
            else:
                break

        pid = ready_queue.pop(0)
        start_time = current_time
        
        if rem_burst[pid] > quantum:
            current_time += quantum
            rem_burst[pid] -= quantum
            end_time = current_time
            gantt_history.append((pid, start_time, end_time))
        else:
            current_time += rem_burst[pid]
            end_time = current_time
            gantt_history.append((pid, start_time, end_time))
            rem_burst[pid] = 0
            completed += 1
            
            tat = current_time - arrival_time[pid]
            wt = tat - burst_time[pid]
            results[pid] = {
                'Process': pid,
                'Arrival Time': arrival_time[pid],
                'Burst Time': burst_time[pid],
                'Completion Time': current_time,
                'Turnaround Time': tat,
                'Waiting Time': wt
            }
            
        # Add newly arrived processes to the queue during this execution block
        for p in processes:
            if p['arrival'] <= current_time and not visited[p['id']]:
                ready_queue.append(p['id'])
                visited[p['id']] = True
                
        # If the current process isn't finished, put it back at the end of the queue
        if rem_burst[pid] > 0:
            ready_queue.append(pid)

    # Convert results dict to a ordered DataFrame matching original process list
    df_results = pd.DataFrame([results[p['id']] for p in processes])
    return df_results, gantt_history