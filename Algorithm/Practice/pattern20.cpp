#include <bits/stdc++.h>
using namespace std;

int main() {
  int n;
  cout << "Enter the value of n : ";
  cin >> n;

  for (int i = 0; i < 2*n-1; i++) {
    for (int j = 0; j < 2*n-1; j++) {
      if (j <= min({i, (2*n-1)-(i+1)}) || j >= (2*n-1)-min((i+1), (2*n-1)-(i))){
        cout << "*" ;
      }else{
        cout << " ";
      }
    }
    cout << endl;
  }
  return 0;
}