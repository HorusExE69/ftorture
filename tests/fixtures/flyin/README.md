*This project has been created as part of the 42 curriculum by ftorture.*

# Fly-in (reference used by ftorture's tests)

## Description
Routes drones from the start hub to the end hub in as few turns as possible.

## Instructions
`make run MAP=maps/example.txt`

## Algorithm
Prioritised planning: each drone takes the earliest path left free in a
time-expanded graph (zone and connection reservations per turn).

## Visual representation
Terminal output only (the turns); colours are left out on purpose.

## Example
Input `maps/example.txt`, output: `D1-a D2-b` lines, one per turn.

## Resources
The subject. AI: none.
