# CPU Scheduling Simulator

A Python application that simulates different CPU scheduling algorithms with a visual interface. This tool helps understand how various scheduling strategies handle process execution in both single and multi-processor environments.

## Purpose

This simulator demonstrates the behavior of common CPU scheduling algorithms used in operating systems:

- **First Come First Served (FCFS)** - Processes are executed in order of arrival
- **Shortest Job Next (SJN)** - Non-preemptive algorithm that picks the shortest burst time first
- **Priority Scheduling** - Processes with higher priority numbers execute first
- **Round Robin (RR)** - Time-sliced execution with a configurable quantum
- **Rate Monotonic Scheduling (RMS)** - Real-time scheduling based on process periods

Each algorithm can run on single or multiple CPUs, and the simulator calculates important metrics like waiting time, turnaround time, and CPU utilization.

## Features

- Interactive GUI for adding processes with different attributes
- Support for both single-processor and multi-processor scheduling
- Visual Gantt charts showing process execution timelines
- Automatic calculation of performance metrics
- Real-time console output showing scheduling decisions
- Color-coded process visualization

## Requirements

- Python 3.x
- tkinter (usually included with Python)
- matplotlib

## Installation

1. Make sure you have Python installed on your system
2. Install matplotlib if not already installed:
   ```bash
   pip install matplotlib
   ```
3. Download or clone this repository
4. Run the program:
   ```bash
   python cpusim.py
   ```

## How to Use

### Adding Processes

1. **Set Process Parameters:**
   - **Arrival Time**: When the process arrives in the system
   - **Burst Time**: How long the process needs to execute
   - **Priority**: Process priority (higher numbers = higher priority)
   - **Period**: For RMS scheduling, the process period

2. **Click "Add Process"** to add the process to your simulation

### Configuring the System

1. **Set Quantum**: For Round Robin scheduling, specify the time slice
2. **Set Processors**: Choose how many CPUs to simulate (1-10)

### Running Simulations

1. **Choose a Scheduling Algorithm** by clicking one of the algorithm buttons:
   - FCFS, SJN, Priority Scheduling, Round Robin, or RMS

2. **View Results** in the console output, which shows:
   - Process execution order
   - Start and finish times
   - Waiting and turnaround times
   - Average metrics
   - CPU utilization

3. **Show Gantt Chart** button appears after running a simulation
   - Click it to see a visual timeline of process execution
   - Different colors represent different processes

### Understanding the Output

**Console Output includes:**
- Individual process statistics (PID, arrival, burst, start, finish, waiting, turnaround)
- Average waiting time across all processes
- Average turnaround time across all processes
- CPU utilization percentage

**Gantt Charts show:**
- Time on the x-axis
- CPU/Processor on the y-axis (for multi-processor)
- Colored bars representing when each process runs
- Process labels (P1, P2, etc.) on each time slice

### Tips for Effective Use

1. **Start Simple**: Try FCFS with 2-3 processes to understand the interface
2. **Compare Algorithms**: Run the same process set through different schedulers
3. **Experiment with Parameters**: 
   - Try different arrival times to see convoy effects
   - Adjust quantum size in Round Robin
   - Test multi-processor scenarios
4. **Use Reset**: Clear processes between experiments for clean comparisons

### Example Workflow

1. Add processes: P1 (arrival=0, burst=5), P2 (arrival=1, burst=3), P3 (arrival=2, burst=8)
2. Set processors to 1
3. Run FCFS - note the waiting times
4. Run SJN on the same processes - compare the results
5. Set quantum to 2 and run Round Robin
6. View Gantt charts to visualize the differences

### Multi-Processor Notes

- When processors > 1, the simulator uses a greedy assignment strategy
- Each algorithm adapts to utilize multiple CPUs
- Gantt charts show separate timeline rows for each CPU
- CPU utilization is calculated across all processors

### Rate Monotonic Scheduling (RMS)

- Requires setting meaningful period values for processes
- Shows a 60-second simulation by default
- Checks if the process set is schedulable using RMS theory
- Displays timeline showing which process runs at each time unit

## Troubleshooting

**"Please set a quantum first"** - Set a quantum value before running Round Robin

**"CPU Utilization too high"** - For RMS, the process set exceeds theoretical limits

**Empty Gantt chart** - Make sure you've run a scheduling algorithm first

**Process list is empty** - Add at least one process before running algorithms

## Educational Use

This simulator is designed for students learning operating systems concepts. It provides hands-on experience with:

- Understanding scheduling algorithm behavior
- Comparing algorithm performance
- Visualizing process execution patterns
- Analyzing system utilization and efficiency
- Exploring multi-processor scheduling challenges

The visual feedback makes abstract scheduling concepts concrete and helps build intuition about when different algorithms work best.