CXXFLAGS ?= -O2 -Wall -Wextra
PYTHON ?= python3

ENGINE = src/MatchingEngine.cpp src/OrderBook.cpp src/Order.cpp src/Trade.cpp
HEADERS = $(wildcard include/*.h)

.PHONY: gui test benchmark

gui: build/order-session
	$(PYTHON) desktop/interface.py build/order-session

test: build/order-book-tests
	./build/order-book-tests

benchmark: build/matching-engine
	./build/matching-engine

build/order-session: desktop/OrderSession.cpp $(ENGINE) $(HEADERS) | build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -std=c++17 -Iinclude $(filter %.cpp,$^) -o $@

build/order-book-tests: tests/OrderBookTests.cpp $(ENGINE) $(HEADERS) | build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -std=c++17 -Iinclude $(filter %.cpp,$^) -o $@

build/matching-engine: src/Main.cpp src/MarketSimulator.cpp $(ENGINE) $(HEADERS) | build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -std=c++17 -Iinclude $(filter %.cpp,$^) -o $@

build:
	mkdir -p $@
