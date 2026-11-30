#include "MatchingEngine.h"

#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <sstream>
#include <string>

int main() {
    // The engine borrows pointers into this map. Erase orders only after
    // matching or cancellation has removed them from the book.
    std::map<int, Order> activeOrders;
    MatchingEngine engine;
    int nextId = 1;
    std::cout << std::fixed << std::setprecision(2);

    for (std::string line; std::getline(std::cin, line);) {
        std::istringstream input(line);
        std::string command, extra;
        input >> command;
        if (command == "submit") {
            std::string side;
            int cents, quantity;
            if (!(input >> side >> cents >> quantity) || (input >> extra) ||
                (side != "buy" && side != "sell") || cents <= 0 || quantity <= 0) {
                std::cout << "error Invalid order.\n" << std::flush;
                continue;
            }
            if (nextId == std::numeric_limits<int>::max()) {
                std::cout << "error Order ID limit reached.\n" << std::flush;
                continue;
            }

            const int id = nextId++;
            auto order = activeOrders.try_emplace(
                id, id, side == "buy" ? Side::Buy : Side::Sell,
                cents / 100.0, quantity, id
            ).first;
            std::vector<Trade> trades;
            engine.submitOrder(&order->second, trades);
            const double remaining = order->second.getQuantity();
            std::cout << "accepted " << id << ' ' << static_cast<int>(remaining) << '\n';
            for (const Trade& trade : trades) {
                std::cout << "trade " << trade.getBuyId() << ' ' << trade.getSellId()
                          << ' ' << trade.getPrice() << ' '
                          << static_cast<int>(trade.getQuantity()) << '\n';
                const int restingId = trade.getBuyId() == id ? trade.getSellId() : trade.getBuyId();
                auto restingOrder = activeOrders.find(restingId);
                if (restingOrder->second.getQuantity() == 0) {
                    activeOrders.erase(restingOrder);
                }
            }
            if (remaining == 0) {
                activeOrders.erase(order);
            }
        } else if (command == "cancel") {
            int id;
            if (!(input >> id) || (input >> extra) || !engine.cancelOrder(id)) {
                std::cout << "error That order is no longer open.\n" << std::flush;
                continue;
            }
            activeOrders.erase(id);
            std::cout << "cancelled " << id << '\n';
        } else {
            std::cout << "error Unknown command.\n" << std::flush;
            continue;
        }

        for (const auto& [id, order] : activeOrders) {
            std::cout << "order " << id << ' '
                      << (order.getSide() == Side::Buy ? "buy" : "sell") << ' '
                      << order.getPrice() << ' ' << static_cast<int>(order.getQuantity()) << '\n';
        }
        std::cout << "end\n" << std::flush;
    }
}
