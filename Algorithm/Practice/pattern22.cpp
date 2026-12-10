#include <bits/stdc++.h>
using namespace std;

int main() {
  int n;
  cout << "Enter the value of n : ";
  cin >> n;

  for (int i = 0; i < 2 * n - 1; i++) {
    for (int j = 0; j < 2 * n - 1; j++) {
      int val = n - min({i,j,(2*n-1)-(i+1),(2*n-1)-(j+1)});
      cout << val <<  " ";
    }
    cout << endl;
  }
  return 0;
}