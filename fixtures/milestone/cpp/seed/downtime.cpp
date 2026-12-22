#include <iostream>
#include <vector>
#include <utility>
using Window = std::pair<int,int>;
long long downtime(const std::vector<Window>& windows) {
    int total = 0;
    for (auto w : windows) total += w.second - w.first;
    return total;
}
int main() {
    std::vector<Window> rows;
    int a, b;
    while (std::cin >> a >> b) rows.emplace_back(a,b);
    std::cout << downtime(rows) << '\n';
}
