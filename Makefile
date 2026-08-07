CXX = g++
CXXFLAGS = -O2 -Wall -Iinclude

.PHONY: test clean

test: bin/test_capacity
	./bin/test_capacity

bin/test_capacity: tests/test_capacity.cpp src/capacity.cpp | bin
	$(CXX) $(CXXFLAGS) -o $@ $^

bin:
	mkdir -p bin

clean:
	rm -rf bin
