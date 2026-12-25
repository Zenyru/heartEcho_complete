#!/bin/sh
# Tests the heartbeat maths on a computer, with a pretend pulse sensor. Needs g++.
cd "$(dirname "$0")" && g++ -std=c++17 -O1 -Wall -Wextra -Wno-unused-parameter -I fake -o /tmp/heartecho_test sim.cpp && /tmp/heartecho_test
