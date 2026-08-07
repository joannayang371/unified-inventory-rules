CXX = g++
CXXFLAGS = -O2 -Wall -Wextra

BIN = bin
VECTORS = oss_capacity/capacity_vectors.json

all: $(BIN)/test_vectors

$(BIN):
	mkdir -p $(BIN)

$(BIN)/test_vectors: cpp/capacity.o cpp/test_vectors.o | $(BIN)
	$(CXX) $(CXXFLAGS) -o $@ $^

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c -o $@ $<

test: $(BIN)/test_vectors
	$(BIN)/test_vectors $(VECTORS)
	pytest -q

clean:
	rm -rf $(BIN) cpp/*.o

.PHONY: all test clean
