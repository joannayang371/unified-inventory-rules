CXX = g++
CXXFLAGS = -O2 -Wall -std=c++11 -I.

test: build/test_capacity
	./build/test_capacity

build:
	mkdir -p build

build/test_capacity: tests/test_capacity.cpp inventory_rules/capacity.cpp inventory_rules/capacity.h | build
	$(CXX) $(CXXFLAGS) -o $@ tests/test_capacity.cpp inventory_rules/capacity.cpp

clean:
	rm -rf build

.PHONY: test clean
