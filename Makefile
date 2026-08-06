CXX = g++
CXXFLAGS = -O2 -Wall -Icpp/include
BIN = bin

all: $(BIN)/test_capacity

$(BIN):
	mkdir -p $(BIN)

$(BIN)/test_capacity: cpp/src/capacity.cpp cpp/tests/test_capacity.cpp | $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $^

test: $(BIN)/test_capacity
	$(BIN)/test_capacity spec/capacity_cases.csv

clean:
	rm -rf $(BIN)

.PHONY: all test clean
