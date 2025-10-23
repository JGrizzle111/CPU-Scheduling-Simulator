#Josh Grizzle
#ITEC 3265 Section 01: Operating Systems
#Dr. Hope
#10/12/25

# CPU Scheduling Simulator (uses Tkinter + Matplotlib)
#
# This app lets you add processes and see how different CPU schedulers handle them.

####References####
# GeeksforGeeks. (2017, June 17). Python Tkinter. GeeksforGeeks. 
#   https://www.geeksforgeeks.org/python/python-gui-tkinter/#GeeksforGeeks. 
#   (2019, June 20). 
# Python | Basic Gantt chart using Matplotlib. GeeksforGeeks. 
#   https://www.geeksforgeeks.org/python/python-basic-gantt-chart-using-matplotlib/
#   Leekha, G. (2023, April 13). 
#  Printing a list to a Tkinter Text widget. Www.tutorialspoint.com. 
#   https://www.tutorialspoint.com/printing-a-list-to-a-tkinter-text-widget
# matplotlib.axes.Axes.barh — Matplotlib 3.10.7 documentation. 
#   (2025). Matplotlib.org. https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.barh.html
#  TkDocs Tutorial. (2025). Tkdocs.com. https://tkdocs.com/tutorial

####Imports####
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import *
import sys

####Console redirection (print -> UI Text)####
# Redirect stdout so print() shows in the on-screen console.
class ConsoleRedirect:
    def __init__(self, text_widget):
        self.text_widget = text_widget
    
    def write(self, message):
        self.text_widget.insert(tk.END, message)
        self.text_widget.see(tk.END)
    
    def flush(self):
        pass

# A Process class with arrival, burst, priority, and period (for RMS).
class Process:
    def __init__(self, pid, arrival_time, burst_time, priority, period):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.priority = priority
        self.period = period
    
    def __repr__(self):
        return f"(Process={self.pid}, arrival={self.arrival_time}, burst={self.burst_time})"

####Helper Functions####
# Theoretical RMS utilization using sum(C/T) over processes.
def cpu_utilization(processes):
    U = sum(p.burst_time/p.period for p in processes)
    return U
# Helper funtcion print schedule-based CPU utilization for the computed timeline
# Compute utilization from the scheduled window using start/finish times.
def print_schedule_cpu_utilization(processes, num_procs=1):
    try:
        if not processes:
            print("CPU Utilization: 0.0% (0.00)")
            return
        # determine schedule window from start/finish times (set by compute functions)
        starts = [getattr(p, "start_time", None) for p in processes]
        finishes = [getattr(p, "finish_time", None) for p in processes]
        # Fallbacks if attributes are missing
        valid_starts = [s for s in starts if s is not None]
        valid_finishes = [f for f in finishes if f is not None]
        if not valid_starts or not valid_finishes:
            print("CPU Utilization: N/A (compute schedule first)")
            return
        start_time = min(valid_starts)
        end_time = max(valid_finishes)
        active_window = max(end_time - start_time, 0)
        total_burst = sum(p.burst_time for p in processes)
        capacity_time = num_procs * active_window
        util = (total_burst / capacity_time) if capacity_time > 0 else 0.0
        util = max(0.0, min(util, 1.0))  # clamp to [0,1]
        print(f"CPU Utilization: {util*100:.1f}% ({util:.2f})")
    except Exception as e:
        print(f"CPU Utilization: error computing ({e})")

####Global variables shared by UI callbacks####
total_processes = 0
processes = []
num_processors = 1
quantum = 0
#assigns a color to each process for rendering Gantt charts later
colors = plt.cm.tab10.colors
color_map = {p.pid: colors[i % len(colors)] for i, p in enumerate(processes)}
# tracks whether the schedule is valid
schedule_valid = False
# tracks whether the selected computation is Round Robin
round_robin = False
#timelines lists for Round Robin and RMS scheduling
rr_timeline = []
rms_timeline = []
#tracks whether selected computation is RMS
rms = False

####Scheduling algorithms####

# First Come First Served on a single CPU.
def fcfs_compute():
    global num_processors
    global round_robin
    global schedule_valid

    if num_processors != 1:
        fcfs_compute_multi(num_processors)
        return
        

    round_robin = False
    console_widget["state"] = "normal"
    processes.sort(key=lambda p: p.arrival_time)

    current_time = 0
    for process in processes:
        process.start_time = max(current_time, process.arrival_time)
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        current_time = process.finish_time
    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    # Reveal the Gantt button once output is ready
    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)

    print("PID\tArrival\tBurst\tStart\tFinish\tWaiting\tTurnaround")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t"
              f"{process.start_time}\t{process.finish_time}\t"
              f"{process.waiting_time}\t{process.turnaround_time}")

    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    # utilization for single CPU over the scheduled window
    print_schedule_cpu_utilization(processes, 1)
    console_widget["state"] = "disabled"

# FCFS across multiple CPUs by always picking the soonest-free CPU.
def fcfs_compute_multi(num_processors):
    global round_robin
    global schedule_valid
    round_robin = False
    console_widget["state"] = "normal"

    processes.sort(key= lambda p: p.arrival_time)

    processor_times = [0] * num_processors

    for process in processes:
        soonest_processor = processor_times.index(min(processor_times))

        process.start_time = max(process.arrival_time, processor_times[soonest_processor])
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        processor_times[soonest_processor] = process.finish_time
        process.processor = soonest_processor

    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10, pady=10)

    print("PID\tArrival\tBurst\tPriority\tStart\tFinish\tWaiting\tTurnaround\tCPU")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t{process.priority}\t"
            f" {process.start_time}\t{process.finish_time}\t"
            f"{process.waiting_time}\t{process.turnaround_time}\t{process.processor+1}")

    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    # utilization across all CPUs over the scheduled window
    print_schedule_cpu_utilization(processes, num_processors)
    console_widget["state"] = "disabled"

# Shortest Job Next on a single CPU (non-preemptive).
def sjn_compute():
    global schedule_valid
    global round_robin
    global num_processors

    if num_processors != 1:
        sjn_compute_multi(num_processors)
        return

    round_robin = False
    console_widget["state"] = "normal"
    processes.sort(key=lambda p: p.burst_time)

    current_time = 0
    for process in processes:
        process.start_time = max(current_time, process.arrival_time)
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        current_time = process.finish_time
    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    # Reveal the Gantt button once output is ready
    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)

    print("PID\tArrival\tBurst\tStart\tFinish\tWaiting\tTurnaround")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t"
              f"{process.start_time}\t{process.finish_time}\t"
              f"{process.waiting_time}\t{process.turnaround_time}")

    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, 1)
    console_widget["state"] = "disabled"

# Shortest Job Next across multiple CPUs (non-preemptive).
def sjn_compute_multi(num_processors):
    global schedule_valid
    global round_robin
    round_robin = False
    console_widget["state"] = "normal"

    # Sort processes by burst time (SJN)
    processes.sort(key=lambda p: p.burst_time)

    # Track processor availability
    processor_times = [0] * num_processors

    for process in processes:
        soonest_processor = processor_times.index(min(processor_times))
        process.start_time = max(process.arrival_time, processor_times[soonest_processor])
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        processor_times[soonest_processor] = process.finish_time
        process.processor = soonest_processor  # store processor index

    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10, pady=10)

    print("PID\tArrival\tBurst\tStart\tFinish\tWaiting\tTurnaround\tCPU")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t{process.start_time}\t{process.finish_time}\t{process.waiting_time}\t{process.turnaround_time}\t{process.processor+1}")
    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, num_processors)
    console_widget["state"] = "disabled"

# Priority Scheduling on a single CPU.
def ps_compute():
    global num_processors
    global schedule_valid
    global round_robin
    round_robin = False
    #run multiprocessor computation if number of processors is more than 1
    if num_processors > 1:
        ps_compute_multi(num_processors)
        return
    
    console_widget["state"] = "normal"
    processes.sort(key=lambda p: p.priority, reverse=True)

    current_time = 0
    for process in processes:
        process.start_time = max(current_time, process.arrival_time)
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        current_time = process.finish_time
    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    # Reveal the Gantt button once output is ready
    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)

    print("PID\tArrival\tBurst\tPriority\tStart\tFinish\tWaiting\tTurnaround")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t{process.priority}\t"
            f" {process.start_time}\t{process.finish_time}\t"
            f"{process.waiting_time}\t{process.turnaround_time}")

    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, 1)
    console_widget["state"] = "disabled"

# Priority Scheduling across multiple CPUs (non-preemptive).
def ps_compute_multi(num_processors):
    global schedule_valid
    global round_robin
    round_robin = False
        
    console_widget["state"] = "normal"
    processes.sort(key=lambda p: p.priority, reverse=True)

    processor_times = [0] * num_processors

    
    for process in processes:
        soonest_processor = processor_times.index(min(processor_times))
        process.start_time = max(process.arrival_time, processor_times[soonest_processor])
        process.finish_time = process.start_time + process.burst_time
        process.waiting_time = process.start_time - process.arrival_time
        process.turnaround_time = process.finish_time - process.arrival_time
        processor_times[soonest_processor] = process.finish_time
        process.processor = soonest_processor
    schedule_valid = True

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    # Reveal the Gantt button once output is ready
    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)

    print("PID\tArrival\tBurst\tPriority\tStart\tFinish\tWaiting\tTurnaround\tCPU")
    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t{process.priority}\t"
            f" {process.start_time}\t{process.finish_time}\t"
            f"{process.waiting_time}\t{process.turnaround_time}\t   {process.processor+1}")

    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, num_processors)
    console_widget["state"] = "disabled"

# Round Robin on a single CPU using a fixed quantum.
def rr_compute():
    global num_processors, schedule_valid, round_robin, rr_timeline, color_map
    
    if num_processors > 1:
        rr_compute_multi(num_processors)
        return
    
    color_map = {p.pid: colors[i % len(colors)] for i, p in enumerate(processes)}  # rebuild by pid
    round_robin = True
    console_widget["state"] = "normal"

    if quantum <= 0:
        print("Please set a quantum first.")
        console_widget["state"] = "disabled"
        return
    
    processes.sort(key=lambda p: p.arrival_time)
    ready_queue = []
    rr_timeline = []
    current_time = 0
    remaining = {process.pid: process.burst_time for process in processes}
    finished = set()
    n = len(processes)

    while len(finished) < n:
        for process in processes:
            if process.arrival_time <= current_time and process.pid not in finished and process not in ready_queue:
                ready_queue.append(process)
            
        if not ready_queue:
            current_time += 1
            continue

        process = ready_queue.pop(0)
        start_time = current_time
        execute_time = min(quantum, remaining[process.pid])
        current_time += execute_time
        remaining[process.pid] -= execute_time
        end_time = current_time



        rr_timeline.append((process.pid, start_time, end_time))

        for p in processes:
            if p.arrival_time <= current_time and p.pid not in finished and p not in ready_queue and p.pid != process.pid:
                ready_queue.append(p)

        # Requeue unfinished process
        if remaining[process.pid] > 0:
            ready_queue.append(process)
        else:
            process.finish_time = end_time
            process.turnaround_time = process.finish_time - process.arrival_time
            process.waiting_time = process.turnaround_time - process.burst_time
            finished.add(process.pid)
    schedule_valid = True
    print("PID\tArrival\tBurst\tFinish\tWaiting\tTurnaround")

    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t{process.finish_time}\t{process.waiting_time}\t{process.turnaround_time}")
    n = len(processes)
    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, 1)

    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)
    
    console_widget["state"] = "disabled"

# Round Robin across multiple CPUs using the same quantum for all.
def rr_compute_multi(num_processors):
    global schedule_valid, round_robin, rr_timeline, color_map
    round_robin = True
    console_widget["state"] = "normal"

    if quantum <= 0:
        print("Please set a quantum first.")
        console_widget["state"] = "disabled"
        return
    
    processes.sort(key=lambda p: p.arrival_time)
    rr_timeline = []
    ready_queue = []
    current_time = 0
    remaining = {p.pid: p.burst_time for p in processes}
    finished = set()
    n = len(processes)

    processor_states = [None] * num_processors
    processor_end_times = [0] * num_processors

    while len(finished) < n:
        for process in processes:
            if process.arrival_time <= current_time and process.pid not in finished and process not in ready_queue:
                ready_queue.append(process)
        
        for i in range(num_processors):
            if processor_states[i] is not None and processor_end_times[i] <= current_time:
                pid = processor_states[i].pid
                if remaining[pid] > 0:
                    ready_queue.append(processor_states[i])
                else:
                    processor_states[i].finish_time = processor_end_times[i]
                    processor_states[i].turnaround_time = processor_states[i].finish_time - processor_states[i].arrival_time
                    processor_states[i].waiting_time = processor_states[i].turnaround_time - processor_states[i].burst_time
                    finished.add(pid)
                processor_states[i] = None
        
        for i in range(num_processors):
            if processor_states[i] is None and ready_queue:
                process  = ready_queue.pop(0)
                start_time = current_time
                execute_time = min(quantum, remaining[process.pid])
                end_time = start_time + execute_time
                remaining[process.pid] -= execute_time

                processor_states[i] = process
                processor_end_times[i] = end_time

                if execute_time > 0:
                    rr_timeline.append((process.pid, i, start_time, end_time))

        next_process = min(
            [t for  t in processor_end_times if t > current_time] + 
            [p.arrival_time for p in processes if p.arrival_time > current_time] or [current_time + 1]
        )

        current_time = next_process
    schedule_valid = True

    print("PID\tArrival\tBurst\tFinish\tWaiting\tTurnaround")
    total_waiting_time = sum(p.waiting_time for p in processes)
    total_turnaround_time = sum(p.turnaround_time for p in processes)

    for process in processes:
        print(f"{process.pid}\t{process.arrival_time}\t{process.burst_time}\t"
            f"{process.finish_time}\t{process.waiting_time}\t{process.turnaround_time}")

    print(f"\nAverage waiting time: {total_waiting_time / n:.2f}")
    print(f"Average turnaround time: {total_turnaround_time / n:.2f}")
    print_schedule_cpu_utilization(processes, num_processors)

    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10, pady=10)

    console_widget["state"] = "disabled"

# Rate Monotonic Scheduling simulation for a given window.
# Lower period means higher priority. Prints a simple timeline and utilization.
def rms_compute(simulation_time=60):
    global schedule_valid, rms, round_robin, rms_timeline, num_processors
    schedule_valid = True
    rms = True
    round_robin = False
    console_widget["state"] = "normal"
    
    U = cpu_utilization(processes)
    n = len(processes)
    U_rm_max = n * (2**(1/n)-1)

    if U > U_rm_max:
        print(f"CPU Utilization (RMS bound): {U:.2f} ({U*100:.1f}%)\nRMS Utilization Limit: {U_rm_max:.2f} ({U_rm_max*100:.1f}%)")
        print("Error: CPU Utilization too high!")
        return
    # Sort processes by period for RMS priority
    processes.sort(key=lambda p: p.period)
    
    current_time = 0

    # Track active instances of processes
    active_instances = []

    # Initialize process attributes
    for process in processes:
        process.next_release_time = process.arrival_time
        process.deadline_missed = False

    print("Time\tRunning Process")

    while current_time < simulation_time:
        # Release new instances if period reached
        for process in processes:
            if current_time == process.next_release_time:
                active_instances.append({
                    "process": process,
                    "remaining_time": process.burst_time,
                    "deadline": current_time + process.period
                })
                process.next_release_time += process.period

        # Remove finished or deadline-missed instances
        for instance in active_instances[:]:
            if instance["remaining_time"] <= 0:
                active_instances.remove(instance)
            elif current_time >= instance["deadline"] and instance["remaining_time"] > 0:
                instance["process"].deadline_missed = True
                active_instances.remove(instance)

        # Assign processes to open processor
        for processor_id in range(num_processors):
            if active_instances:
                active_instances.sort(key=lambda x: x["process"].period)
                running = active_instances.pop(0)
                running["remaining_time"] -= 1
                rms_timeline.append((processor_id, running["process"].pid, current_time, current_time + 1))
                print(f"Time={current_time}\tCPU{processor_id + 1}: P{running["process"].pid}")

                if running["remaining_time"] > 0:
                    active_instances.append(running)

            else:
                rms_timeline.append((processor_id, "Idle", current_time, current_time + 1))
                print(f"Time={current_time}\tCPU{processor_id + 1}: Idle")
        current_time += 1

    # Process summary
    print("\nProcess Summary:")
    for p in processes:
        print(f"P{p.pid} - Period={p.period}, Burst={p.burst_time}, Deadline Missed={p.deadline_missed}")

    # After simulation, report utilization based on timeline (busy over simulation window)
    total_busy = 0
    max_end = 0
    for entry in rms_timeline:
        # Support both (pid, start, end) and (cpu, pid, start, end)
        if len(entry) == 4:
            _, pid, start, end = entry
        elif len(entry) == 3:
            pid, start, end = entry
        else:
            continue
        if pid != "Idle":
            total_busy += (end - start)
        if end > max_end:
            max_end = end
    duration = max(max_end, 1)
    capacity = max(num_processors, 1) * duration
    util_sim = (total_busy / capacity) if capacity > 0 else 0.0
    print(f"\nCPU Utilization (simulated): {util_sim*100:.1f}% ({util_sim:.2f})")

    console_widget["state"] = "disabled"

    if not gantt_button.winfo_ismapped():
        gantt_button.pack(padx=10,pady=10)

    return rms_timeline
####Rendering functions####

#Render an RMS Gantt chart
def render_rms_gantt(rms_timeline):
    global color_map
    processor_ids = sorted({cpu for cpu, _, _, _ in rms_timeline})
    process_ids = sorted({pid for _, pid, _, _ in rms_timeline if pid != "Idle"})
    color_map["Idle"] = "lightgray"

    fig, ax = plt.subplots(figsize=(10, 2 + 0.3 * len(process_ids)))

    y_positions = {cpu_id: i for i, cpu_id in enumerate(processor_ids)}
    y_labels = [f"CPU{cpu + 1}" for cpu in processor_ids]

    for cpu_id in processor_ids:
        y = y_positions[cpu_id]
        for _, pid, start, end in [e for e in rms_timeline if e[0] == cpu_id]:
            ax.barh(y=y, left=start, width = end - start, color = color_map.get(pid, "gray"), edgecolor='black', height=0.5)
    
    for pid in process_ids + ["Idle"]:
        ax.barh(0,0, color=color_map.get(pid, "gray"), label=pid)

    ax.set_xlabel("Time")
    ax.set_ylabel("Processors")
    ax.set_title("Rate Monotonic Scheduling (RMS) Gantt Chart")
    
    if len(processor_ids) == 1:
        ax.set_yticks([])
    else:
        ax.set_yticks(list(y_positions.values()))
        ax.set_yticklabels(y_labels)
    
    ax.set_xlim(0, max(end for _, _, _, end in rms_timeline))
    ax.grid(axis="x", linestyle = "--", alpha=0.5)
    
    ax.legend(title="Processes",loc="upper left", bbox_to_anchor=(0, -0.15), ncol=min(len(process_ids) + 1, 6), fancybox=True, shadow=False)
    
    plt.tight_layout()
    plt.show()

# Render a simple one-lane Gantt for single-CPU non-preemptive schedules.
def render_normal_gantt():
    if not processes or not schedule_valid:
        print("Compute the schedule firt (or recompute after adding processes).")
        return

    fig, ax = plt.subplots(figsize=(len(processes)*1.5, 2))

    for process in processes:
        ax.barh(y=0, width=process.burst_time, left=process.start_time, height=0.5, edgecolor='black', label=f"P{process.pid}")

    ax.set_ylim(-0.5, 0.5)
    ax.set_yticks([0])
    ax.set_yticklabels([1])
    ax.set_ylabel("Processor")
    ax.set_xlabel("Time since start")
    ax.set_title("Gantt Chart")

    for p in processes:
        ax.text(x=p.start_time + p.burst_time/2, y=0, s=f"P{p.pid}", ha='center', va='center', color='white', fontweight='bold')

    plt.show()

# Render a multi-lane Gantt where each row is a CPU.
def render_multi_normal_gantt(num_processors):
    #console_widget["state"] = "normal"
    if not processes or not schedule_valid:
        print("Compute the schedule first (or recompute after changing settings).")
        return
    #console_widget["state"] = "disabled"
    
    processor_times = [0] * num_processors
    processor_assignments = [[] for _ in range(num_processors)]

    for process in processes:
        soonest_processor = processor_times.index(min(processor_times))
        process.processor = soonest_processor
        processor_assignments[soonest_processor].append(process)
        processor_times[soonest_processor] = process.finish_time
    
    fig, ax = plt.subplots(figsize=(len(processes)*1.5, num_processors*1.5))

    for process in processes:
        ax.barh(y=process.processor, width=process.burst_time, left=process.start_time, height=0.5, edgecolor='black', label=f"P{process.pid}")
        ax.text(x=process.start_time + process.burst_time / 2, y=process.processor, s=f"P{process.pid}", ha="center", va="center", color="white", fontweight="bold")

    ax.set_ylim(-0.5, num_processors - 0.5)
    ax.set_yticks(range(num_processors))
    ax.set_yticklabels([f"CPU {i+1}" for i in range(num_processors)])
    ax.set_xlabel("Time since start")
    ax.set_ylabel("Processor")
    ax.set_title("Multiprocessor Gantt Chart")
    plt.show()

# Render the single-CPU Round Robin timeline.
def render_rr_gantt(timeline):
    fig, ax = plt.subplots(figsize=(len(timeline)*1.2, 2))
    y = 0
    for pid, start, end in timeline:
        c = color_map.get(pid, colors[(pid - 1) % len(colors)])  # safe fallback
        ax.barh(y, width=end-start, left=start, height=0.5, color=c, edgecolor='black')
        ax.text(x=(start + end)/2, y=y, s=f"P{pid}", ha='center', va='center', color='white', fontweight='bold')
    
    ax.set_xlabel("Time")
    ax.set_ylabel("Processor")
    ax.set_title("Gantt Chart (Round Robin)")
    ax.set_yticks([])
    plt.show()

# Render the multi-CPU Round Robin timeline.
def render_rr_gantt_multi(num_processors):
    fig, ax = plt.subplots(figsize=(10, num_processors))
    for pid, cpu, start, end in rr_timeline:
        if end > start:
            ax.barh(y=cpu, left=start, width=end - start, height=0.4, color = color_map[pid], edgecolor='black')
            ax.text((start+end)/2, cpu, f"P{pid}", ha='center', va='center', color='white', fontweight='bold')

    ax.set_yticks(range(num_processors))
    ax.set_yticklabels([f"CPU {i+1}" for i in range(num_processors)])
    ax.set_xlabel("Time")
    ax.set_ylabel("Processor")
    ax.set_title("Round Robin (Mulitprocessor) Gantt Chart")
    plt.show()

# Choose the correct renderer based on the last computation mode.
def show_gantt_chart():
    global round_robin
    console_widget["state"] = "normal"
    if rms == True:
        render_rms_gantt(rms_timeline)
    elif round_robin == True and num_processors==1:
        render_rr_gantt(rr_timeline)
    elif round_robin == True and num_processors > 1:
        render_rr_gantt_multi(num_processors)
    elif round_robin == False and num_processors == 1:
        render_normal_gantt()
    elif round_robin == False and num_processors > 1:
        render_multi_normal_gantt(num_processors)
    else:
        print("Error: Please compute a schedule first")
    console_widget["state"] = "disabled"

####Tkinter UI setup####
# setting up the tkinter window
root=Tk()
row_frame1 = tk.Frame(root)
row_frame2 = tk.Frame(root)
row_frame3 = tk.Frame(root)
row_frame4 = tk.Frame(root)
row_frame5 = tk.Frame(root)
row_frame6 = tk.Frame(root)

#Title labels
root.title("CPU Scheduling Simulator")
processes_title = Label(root, text="1: Input your processes:")
cpu_select_title = Label(row_frame3, text="2: Select your CPU Scheduling Algorithm:")
console_title = Label(row_frame5, text="Console Output:")
arrival_title = Label(row_frame1, text="Arrival:")
burst_title = Label(row_frame1, text="Burst:")
priority_title = Label(row_frame1, text="Priority:")
period_title = Label(row_frame1, text="Period:")
quantum_title = Label(row_frame1, text="Quantum:")
num_processors_title = Label(row_frame1, text="Processors:")
processes_title.pack()
row_frame1.pack(pady=10)

#creating the console widget
console_widget = tk.Text(row_frame6, wrap='word', height=10, width=80, state='disabled', relief="solid")
#Adding Processes widgets
process_list = tk.Text(row_frame2, wrap='word', height=10, width=30, state='disabled', relief="solid")
arrival_spinbox = tk.Spinbox(row_frame1, from_=0, to=30, width=3, justify="center", relief="sunken")
burst_spinbox = tk.Spinbox(row_frame1, from_=1.0, to=30, width=3, justify="center", relief="sunken")
priority_spinbox = tk.Spinbox(row_frame1, from_=1.0, to=30, width=3, justify="center", relief="sunken")
period_spinbox = tk.Spinbox(row_frame1, from_=1.0, to=30, width=3, justify="center", relief="sunken")
quantum_spinbox = tk.Spinbox(row_frame1, from_=1.0, to=30, width=3, justify="center", relief="sunken")
num_processors_spinbox = tk.Spinbox(row_frame1, from_=1.0, to=10, width=3, justify="center", relief="sunken")

# Pull the quantum value from the spinbox and store it.
def set_quantum():
    global quantum
    console_widget["state"] = "normal"
    quantum = int(float(quantum_spinbox.get()))
    print(f"Quantum ({quantum}) set!")
    console_widget["state"] = "disabled"

# Pull the processors count from the spinbox and store it.
def set_num_processors():
    global num_processors
    global schedule_valid
    console_widget["state"] = "normal"
    num_processors = int(num_processors_spinbox.get())
    print(f"Number of processors ({num_processors}) set!")
    console_widget["state"] = "disabled"
    schedule_valid = False

row_frame2.pack(pady=10)
process_list.pack(side="left", padx=5, anchor="n")
row_frame3.pack(pady=10)
row_frame4.pack(pady=10)
# Compute buttons
cpu_select_title.pack(pady=10)
fcfs_button = tk.Button(row_frame4, text="First-Come, First-Served (FCFS)", width=20,height=5,wraplength=100, command=fcfs_compute)
sjn_button = tk.Button(row_frame4, text="Shortest Job Next (SJN)(non-preemptive)", width = 20, wraplength=200 ,height=5, command=sjn_compute)
ps_button = tk.Button(row_frame4, text="Priority Scheduling (non-preemptive)", width=20, wraplength=125, height=5, command=ps_compute)
rr_button = tk.Button(row_frame4, text="Round Robin (RR)", width=20, height=5, wraplength=100, command=rr_compute)
rms_button = tk.Button(row_frame4, text="Rate Monotonic Scheduling (RMS)", width=20, height=5, wraplength=100, command=rms_compute)

# Gantt button (created now, appears after compute)
gantt_button = tk.Button(root, text="Show Gantt Chart", width=25, command=show_gantt_chart)

# Create a Process from the inputs and add it to the list.
def add_process():
    global total_processes, schedule_valid, color_map
    process_list["state"] = "normal"
    pid = total_processes + 1
    arrival = int(float(arrival_spinbox.get()))
    burst = int(float(burst_spinbox.get()))
    priority = int(float(priority_spinbox.get()))
    period = int(float(period_spinbox.get()))
    processes.append(Process(pid, arrival, burst, priority, period))
    color_map[pid] = colors[(pid - 1) % len(colors)]  # keep color map in sync
    total_processes += 1
    schedule_valid = False
    process_list.insert(tk.END, f"P{pid}: arrival={arrival}, burst={burst}, priority={priority}, period={period}\n")
    process_list["state"] = "disabled"

# Reset the process list and clear the on-screen widgets.
def clear_processes():
    global processes, total_processes, schedule_valid, rr_timeline, color_map, round_robin
    processes.clear()
    total_processes = 0
    rr_timeline.clear()
    color_map.clear()
    schedule_valid = False
    round_robin = False
    rms = False

    # clear UI
    process_list["state"] = "normal"
    process_list.delete("1.0", tk.END)
    process_list["state"] = "disabled"

    console_widget["state"] = "normal"
    console_widget.delete("1.0", tk.END)
    console_widget["state"] = "disabled"

    # hide Gantt button until next compute
    if gantt_button.winfo_ismapped():
        gantt_button.pack_forget()

#row_frame2 buttons
quantum_button = tk.Button(row_frame2, text="Set Quantum", width=13, height=2, command=set_quantum)
num_processors_button = tk.Button(row_frame2, text="Set Processors", width=13, height=2, command=set_num_processors)
add_button = tk.Button(row_frame2, text="Add Process", width=13, height=2, command=add_process)
clear_button = tk.Button(row_frame2, text="Reset", width=13, height=2, command=clear_processes)

#packing spinboxes
arrival_title.pack(pady=3, padx=3, side="left")
arrival_spinbox.pack(pady=3, padx=3, side="left")
burst_title.pack(pady=3, padx=3, side="left")
burst_spinbox.pack(pady=3, padx=3, side="left")
priority_title.pack(pady=3, padx=3, side="left")
priority_spinbox.pack(pady=3, padx=3, side="left")
period_title.pack(pady=3, padx=3, side="left")
period_spinbox.pack(pady=3, padx=3, side="left")
num_processors_spinbox.pack(pady=3, padx=3, side="right")
num_processors_title.pack(pady=3, padx=3, side="right")
quantum_title.pack(pady=3, padx=3, side="left")
quantum_spinbox.pack(pady=3, padx=3, side="right", anchor="e")

#packing row_frame2 buttons
add_button.pack(padx=50, pady=5, anchor="center")
quantum_button.pack(padx=50, pady=5, anchor="center")
num_processors_button.pack(padx=50, pady=5, anchor="center")
clear_button.pack(padx=50, pady=5, anchor="center")
fcfs_button.pack(side="left", padx=5)
sjn_button.pack(side="left", padx=5)
ps_button.pack(side="left", padx=5)
rr_button.pack(side="left", padx=5)
rms_button.pack(side="left", padx=5)
console_title.pack(pady=10)
console_widget.pack(padx=10, pady=10)
row_frame5.pack(pady=10)
row_frame6.pack(pady=10)
sys.stdout = ConsoleRedirect(console_widget)
root.mainloop()
