# Water Jug Studio · Gallery

[Back to the project](../README.md) · [Video demo](videos/search.mp4) · [Project report](Water-Jug-Studio.pdf)

## Simulator

Jug A turns green at 4 L. The dotted line marks the target.

![Simulator on macOS](images/simulator.png)

## Battle Mode

Both searches take six moves for this puzzle. BFS expands 12 states and DFS expands seven.

![Side-by-side results](images/battle.png)

## Dashboard

A 12 L target exceeds both jug capacities. The dashboard reports that no solution exists.

![Dashboard showing a target above capacity](images/dashboard.png)

## Analytics

The feasibility check runs before any state is expanded. Time is measurable even though expansion counts are zero.

![Analytics for an impossible puzzle](images/impossible.png)
