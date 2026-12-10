# 🐦‍🔥🔥 **C++ NOTES** 🔥🐦‍🔥

<br>

## 🐦‍🔥 FACTS

- The foundation of C++ language is the Standard C language of Dennis Ritchie hence all the library functions of C are valid in C++
- Block Structured: These are those languages that allow procedures and functions to be declared inside another function
- C is a Structured language

<br>

## 🔥 Keywords in C++ [40]

|          |        | Keywords |          |           |
| :------- | :----: | :------: | :------: | --------: |
| auto     | double |   int   |  struct  |       asm |
| break    |  else  |   long   |  switch  |      \_cs |
| case     |  enum  | register |  typeof  |      \_ds |
| char     | extern |  return  |  union  |       far |
| const    | floar |  short  | unsigned |      huge |
| continue |  for  |  signed  |   void   |      near |
| default  |  goto  |  sizeof  | volatile | interrupt |
| do       |   if   |  static  |  while  |    pascal |

<br>

## 🐦‍🔥 HEADER FILE

`#include<iostream>`
This is the preprocessor directive which tells to include the code of this file during compilation

`using namespace std;`
many files may contain functions with same name, so we define std file to use by default for functions like cin and cout.

<br>

## 🐦‍🔥 MAIN FUNCTION

Every c++ code must contain a `main()` funtion and a `return 0;` statement

```cpp
int main(){
  // rest of the code
  return 0;
}
```

<br>

## 🐦‍🔥 COUT AND ENDL

<br>

`cout` is used to print on the screen using `<<`, like `cout << Hello Boss! << how are you ?`

> 📝 NOTE : We declare std as standard file to use functions like cout and cin. Either declare it once at top or write as `std::cout` when using funtions written in it

```cpp
#include <iostream>
using namespace std;
int main(){
cout << "Aanshik is learning CPP" << endl << endl;
}
```

<h3 style="width: 100%; text-align: center; font-size: 20px"> OR </h3>

```cpp
#include <iostream>
int main(){
std::cout << "Aanshik is learning CPP" << endl << endl;
}
```

> 📝 NOTE :&nbsp; `endl` is the endline character newly introduced in c++, although `\n` also exist and is faster than `endl`

## 🔥CIN

```cpp
int main(){
  int num;
  cout << "Enter a number: " ;
  cin >> num;
  cout << " The number is : " <<  num << endl;
}
```

<br>

## 🐦‍🔥 DATA TYPES

> 📝 NOTE : variables start with `_` , `a-z`, `A-Z`

## 🔥 Primary Data Types

- `int` Integer : 4 Bytes
- `char` Character : 1 Byte
- `float` Float : 4 Bytes
- `double` Double : 8 Bytes
- `bool` Boolean : 1 Bytes
- `void` Void : Byte
- `wchar_t` Wide Character : 2 Bytes

| 🔥 Derived | 🔥 User Derived | 🔥Modifiers |
| :--------- | :-------------: | ----------: |
| Function   |      Class      |       short |
| Array      |    Structure    |        long |
| Pointer    |      Union      |    unsigned |
| Reference  |      Enum      |      signed |
|            |    Type Def    |       const |

<br>

## 🐦‍🔥 STRING

## 🔥 string literals

`"string"` is called string literals and stored in read-only memory and hence are immutable

```cpp

  char *str = "Hello";       // ❌ Deprecated
  const char *str = "Hello"; // ✅ Read-only
  str[0] = 'M';              // ❌ Undefined behavior
```

## 🔥 C type Strings

strings formed using character array are mutable

```cpp

  char str1[] = "Hallo";
  char str2[] = {'H', 'e', 'l', 'l', 'o', '\0'};
  str1[1] = 'e';
  str2[0] = 'M'
  cout << str << str2 << endl;

  char str[100];
  scanf("%[^\n]", str);   // read until newline
```

## 🔥 Character array in Cpp

```cpp
  char str[100];
  cin >> str;  // takes only word
  cin.getline(str, size, delimiter) // takes line
  cin.getline(str, 100)
  cin.getline(str, 100, '$') // takes line till $
```

## 🔥 Cpp style strings

```cpp
  string s = "Hello";
  s[0] = 'M';     // ✅ changes to "Mello"
  s += " World";  // ✅ now "Mello World"
  cout << s;
```

> 📝 NOTE : Taking string as input we use the `getline(str,size,delim)` method, otherwise it take only one word

♦️ String Methods & Operations

- `str1 + str2` concatenates two strings
- `str1 == str2` true if equal
- `"Aanshik" < "Singh"` true as S comes after A
- `str.length()` or `str.size()` returns length of string
- `str.empty()` true if empty
- `str.clear()`
- `str.push_back()`
- `str.pop_back()`
- `str.append()`

```cpp
std::string s = "File_";
// Append 5 copies of the character '0'
s.append(5, '0');
// s is now "File_00000"
```

- `str.insert(index, "string")`
- `str.erase(2,5)`
- `str.find("word")`
- `str.rfind("word")`
- `stoi(str)`
- `to_string(145)`
- `str.replace(start, size, "word")`
- `str.substr(start, length)`
- `str.substr(6)` from 6 till last

nasty decide dream stool cash ugly rather orange furnace impact library sponsor hen seminar frown bicycle impose mean few scheme extra master hair member ostrich

<br>

## 🐦‍🔥 VARIABLES & IDENTIFIERS

## 🔥 Identifiers

The names of variables, functions, labels, and various other user-defined objects are called identifiers. They start `a-z`, `A-Z` & `_` and following may contain `0-9` also

## 🔥 Variables

Variables are containers which may hold constants and expressions, they start with a data type followed by an identifier

```cpp
 int num;
 char c = 'A'
 int x = 5, y = 8;
 short int age = 25;
 const PI = 3.1415;
 wchar_t = L'A';
 int infinity = INT_MAX;
```

### 🔥Access Modifiers

- `const` is used to prevent future altering the value of identifiers
- `volatile` allows system to overwrite the variable

### 🔥 Storage Class Specifiers

- `extern` keyword before variable tells the compiler that the variable is defined elsewhere, in an external file
- `static` is used to store the variable even after a function return, they retain value for various function calls
- `Register` store the variable in the registers of the processor (not recommended)
- `auto` makes the type of variable flexible and let compiler decide it

<br>

## 🐦‍🔥 OPERATORS

| 🔥 Arithematic Operators | 🔥 Relational Operators |
| :----------------------: | :---------------------: |
|        a `+` b        |       a `==` b       |
|        a `-` b        |       a `!=` b       |
|        a `*` b        |        a `<` b        |
|        a `/` b        |        a `>` b        |
|        a `%` b        |       a `<=` b       |
|                          |       a `>=` b       |

| 🔥 Logical Operators | 🔥 Unary Operators |
| :------------------: | :----------------: |
|      a `&&` b      |      `i++`      |
|      a `\|\|` b      |      `++i`      |
|        `!`a        |      `i--`      |
|                      |      `--i`      |

| 🔥 Bitwise Operators | 🔥 Assignment Operators |
| :------------------: | :---------------------: |
|      a `&` b      |        a `=` b        |
|      a `\|` b      |       a `+=` b       |
|      a `<<`3      |       a `-=` b       |
|      a `>>`2      |       a `*=` b       |
|      a `^` b      |       a `/=` b       |
|       `~` b       |       a `%=` b       |

> 📝 NOTE : Multiple assignment are possible like
> `int a = b = c = 10`

## 🔥 Pointer Operators

> - `&` it means 'Address of'
> - `*` it means 'at Address'

## 🔥 Sizeof and Comma Operators

> - `sizeof(datatype)` gives size of data type in bytes
> - `,` is used to strings together several expression

> 📝 NOTE : The `,` operators always evaluate left side as void and then combined with right side becomes the final value
> `int x = (y = 4, y + 1)` in this expression, y = 4 is calculated and then y + 1 is done to finally assign to x as 5

## 🔥 Reference operator &

```cpp
  int var = 10;
  int &ref = var;  // `ref` is alias for 'var'     ref     var
  ref = 20;      // Modifies 'var' directly          \    /
  cout << var;     // Output: 20                      [20]
```

<br>

## 🐦‍🔥 CONDITIONAL STATEMENTS

## 🔥 if.. else-if.. else ladder

```c++
if (int grade > 90){
  cout << "Outstanding !!" << "you got A !!" << endl;
}else if (int grade > 80){
  cout << "Excellent !!" << "you got B !!" << endl;
}else if (int grade > 70){
  cout << "Good !!" << "you got C !!" << endl;
}else if (int grade > 60){
  cout << "Improve !!" << "you got D !!" << endl;
}else if (int grade > 50){
  cout << "Poor !!" << "you got E !!" << endl;
}else if (int grade > 40){
  cout << "Failed !!" << "you got F !!" << endl;
}
```

## 🔥 Switch Case

```cpp
switch(key){
  case a: cout << "Hello" << endl;
          break;
  case b: cout << "I am good" << endl;
          break;
  default: cout << " Bye!!" << endl;
}
```

## 🐦‍🔥 LOOP CONSTRUCT

## 🔥 for loop

```cpp
for (int i = 0; i < num; i++) {
  cout << i << endl;
  // do something
}
```

## 🔥 while loop

```cpp
int i = 0
while (i < 10 ) {
  cout << i << endl;
  // do something
}
```

## 🔥 do while loop

```js
int i = 5
do {
  cout << i << endl;
  // do something
} while (i > 10);
```

## 🔥 for each loop

```cpp
  for (int value : vector) {
    cout << value << endl;
  }     // here value is not index but value itself
```

## 🔥 goto, break and continue

```cpp
// goto
x = 1;
loop1:
  x++;
  if ( x < 10 ) goto loop1;
```

```cpp
// break
for (int i = 0; i < 6; i++) {
  if(i == 4)
    break;
  cout << i << " ";
}                        // Output:  0 1 2 3
```

```cpp
// continue
for (int i = 0; i < 6; i++) {
  if(i == 3)
    continue;
  cout << i << " ";
}                        // Output:  0 1 2 4 5
```

<br>

## 🐦‍🔥 FUNCTIONS

```cpp
#include <iostream>
using namespace std;

int sum(int, int);    // function declaration or Prototype

int main() {
  int a = 10, b = 20;
  int c = sum(a, b);     // function call with arguments

  cout << "Sum of " << a << " and " << b << " is " << c;
  return 0;
}

int sum(int x, int y) {    // function definition
  return x + y;
}
```

> 📝 NOTE : funtion declaration can be skipped if it is written before call. `int x, int y` are parameters and the values passed `a,b` are the arguments.

## 🔥 RECURSION

```cpp
int fibo(int num) {
  if (num <= 0)
    return 0;
  if (num > 2)
    return fibo(num - 1) + fibo(num - 2);
  return 1;
}
```

> 📝 NOTE : Recursion of function uses the stack memory after every call new space is allocated and new variables are created and after every return statement control is given to previous call and variables are freed.

> 📝 TASK : read about pass by value and pass by reference

<br>

# 🐦‍🔥 STL - STANDARD TEMPLATE LIBRARY

It is a library of C++ which contain all the prebuilt containers like array, vectors, stack etc and algorithms like sorting etc.

It contains the following:
♦️ `Container`
♦️ `Iterators`
♦️ `Algorithms`
♦️ `Functors`

## 🐦‍🔥 ARRAYS

Arrays in C++ are of two type, one which are basic to C, without any methods, and the other which are included in C++ STL.

## 🔥 Basic C Array

```cpp
// arrays in cpp have fixed size
int arr[5] = {1,2,5,9,7};
char charset[4];
bool truth[] = {true, false, false, true};
```

## 🔥 C++ STL Array

```cpp
#include <array>  // Preprocessor directive for the array
```

```cpp
#include <array>
std::array<int, 5> arr = {1, 2, 3, 4, 5};
```

## 🐦‍🔥 Array Methods

♦️ Element Access

- `arr.at(i)` bounds-checked access (throws exception if out of range).
- `arr[i]` direct access.
- `arr.front()` first element.
- `arr.back()` last element.
- `arr.data()` pointer to underlying raw array, safe even array is empty.
  > 📝 NOTE : `&arr[0]` also give the same thing but undefined behaviour of pointer when empty array.
  >

♦️ Capacity

- `arr.size()` number of elements.
- `arr.max_size()` maximum size (same as size() for array since size is fixed).
- `arr.empty()` checks if array is empty.

♦️ Iterators

- `arr.begin()`, `arr.end()` forward iteration.
- `arr.rbegin()`, `arr.rend()` reverse iteration.
- `arr.cbegin()`, `arr.cend()` const iterators

♦️ Modefiers

- `arr.fill(value)` fills entire array with a value.
- `arr.swap(other)` swaps contents with another array

<br>

## 🐦‍🔥 VECTORS

> 📝 NOTE
>
> - Unlike arrays vectors are dinamic in size.
> - Vector is part of the standard tempelete library (STL) of cpp. It is the collection of basic data structures like queue, stack etc.
> - All the basic data types of stl are called STL containers, hence vector is a stl container.

```cpp
#include <vector>  // Preprocessor directive
```

```cpp
#include <iostream>
#include <vector>
using namespace std;

int main() {
  vector<int> vect;
  vector<int> vect = {1, 2, 3, 4, 5};
  vector<int> vect2(vect)    // vect2 = {1, 2, 3, 4, 5}
  vector<int> vect(5, 0);    // size five with value 0
  vector<int> vect(5);          // by default value 0
  vector<char> vect(5);          // by default value \0
  vector<string> vect(5);          // by default value ""
  vector<int> temp(Iterator1, Iterator2);
  vector<vector<int>> nums = {{2, 5, 1}, {1, 2, 3}, {3, 6}, {1, 2, 1, 2, 1}};   // create a jagged 2d vector
  vector<vector<int>> nums = {3, vector<int>(4, 0)}  // vector with 3 rows and 4 column with value 0
  // Gives temp Sub vector, iterators are like pointers
  return 0;
}
```

## 🔥 Vector Methods

♦️ Capacity

- `vector.size()` returns number of element in vector
- `vector.max_size()` maximum size that can be occupied in memory (It is a huge number).
- `vector.capacity()` returns the total capacity of vector before new memory allocation
- `vector.shrink_to_fit();` It is used to reduce the capacity to the size of vector.

```cpp
  vector<int> v(10);
  v = {1, 2, 3, 4, 5};
                                    // OUTPUT:
  cout << v.size() << endl;         // 5
  cout << v.capacity();             // 10
```

♦️ Element Access

- `vector.at(index)` It works same as vector[ index ]
- `vector.front()` first element
- `vector.back()` last element

♦️ Element Write

- `vector.push_back(value)` allocates space and copies/moves value at last
- `vector.emplace_back(value)` allocates space and adds value directly at last

```cpp
    v.push_back(10);       // copies/moves 10 into vector
    v.emplace_back(20);    // constructs 20 directly in place
```

- `vector.pop_back()` deletes last element leaving the space

♦️ Iterators

- `vector.begin()` returns the iterator or the pointer to the first element
- `vector.end()` returns the iterator or the pointer to the `NEXT` to last element

```cpp
vector<int> temp(vect.begin() + 1, vect.begin() + 4);
// Gives a Sub Vector on passinng iterators
  for (auto i : temp) {    //  auto takes data type automatically
    cout << i << " ";
  }
  cout << endl;
```

```cpp
*(vect.begin())  // first element
*(vect.begin())  // Next to last element (Garbage value)
```

> 📝 NOTE : for `(Itr1, Itr2)` the set is like [Itr1, Itr2) with Itr1 included and Itr2 excluded

- `vector.rbegin()` returns the iterator to the last element
- `vector.rend()` returns the iterator to the element `BEFORE` the first elemrent

```cpp
vector<int>::iterator itr;
  for(itr = vect.begin(); itr != vect.end(); itr++) {
    cout << *itr << " ";
  }
```

```cpp
   for( vector<int>::reverse_iterator itr2 = vect.begin(); itr2 != vect.end(); itr2++) {
    cout << *itr2 << " ";
  }

  //   OR
  // vector<int>::reverse_iterator itr2  understood by auto keyword
  for( auto itr2 = vect.begin(); itr2 != vect.end(); itr2++) {
    cout << *itr2 << " ";
  }
```

♦️ Miscellaneous

- `vector.data()` pointer to underlying raw array, safe even array is empty.
- `vector.clear()` It clears all the elements and size become 0.
- `vector.resize(n, 0)` It changes the size of the vector.
- `vector.erase(Iter)` It clears the element or a range pointed by iter
  ▫️ `vector.erase(IterSt, IterEnd)`
- `vector.empty()` It tells if vector is empty or not.
- `swap(vect1, vect2)` It swaps two vectors not to values in a vecotor

> 📝 NOTE : At runtime when, `push_back()` is used and no further space is left, then new mamory is allocated with double the size of current array.

## 🔥 Static Vs Dynamic Memory

| Static Allocation            | Dynamic Allocation      |
| :--------------------------- | :---------------------- |
| - Allocated at complile time | - Allocated at runtime  |
| - Stored in Stack Memory     | - Stored in heap memory |
| - Example: Array             | - Example: Vector       |

> 📝 NOTE : For Array dynamic memory allocation is done using the malloc, calloc and realloc functions

- `ptr = (int*) malloc(n * sizeof(int));`
- `ptr = (int*) calloc(n, sizeof(int));`
- `ptr = (int*) realloc(ptr, new_size);`

<br>

## 🐦‍🔥 LISTS

Lists are implented using the doubly link list, and can take entry from both sides

```cpp
#include <list>  // Preprocessor directive
```

```cpp
// Initialization

 list<int> ls;
 list<int> ls1 = {2, 5, 6, 8, 9};
 list<int> ls2(ls1);   // Copy of ls1
 list<int> ls3(5, 0);  // {0, 0, 0, 0, 0}
 list<char> l4(10);    // size 10, all '\0'
```

- `list.push_back()`
- `list.push_front()`
- `list.emplace_back()`
- `list.emplace_front()`
- `list.pop_back()`
- `list.pop_front()`
  Other methods like the `clear()`, `erase()`, `empty()`, `size()`,`front()`, `end()`, `begin()`, `end()`, `rbegin()`, `rend()` are same as the vectors.

> 📝 NOTE : We cannot directly use the random index to access elements like ls[4], but we have to use iterators like shown

```cpp
  list<int> l = {10, 20, 30, 40, 50};
  auto it = l.begin();   // points to 10
  advance(it, 3);        // move forward 3 steps
  cout << *it << endl;
```

<br>

## 🐦‍🔥 DEQUE

Deque stands for the Double Ended Queue, means the elements can be inserted and removed from both front and back efficiently.

They have same methods like the lists, just the implementation is done using the queue

```cpp
#include <deque>  // Preprocessor directive
```

```cpp
  deque <int> dq= {1, 5, 9, 4}
```

We can use the random index access in deque like the vector or array, which is not possible in case of list.

<br>

## 🐦‍🔥 PAIR

pair a special container inside the utility library of c++. used to create a pair of same or different datatypes

```cpp
  pair <int, int> p = {1, 5}
  pair <int, char> p1 = {1, 'A'}
  pair <int, pair<char, string>> p2 = {1, {'A', "Student"}}
  cout << p1.first();
  cout << p2.first() << p2.second.first() << p2.second.second();

  vector<pair<int, int>> coordinate = {{2,3}, {5,6}};
  pair.push_back({2,4})  // adds already created pair
  pair.emplace_back(5,9)  // create inplace object
```

<br>

## 🐦‍🔥 STACK

It is a non-sequential container adapter which means that it itself is not a container but uses another container as for its implementation.

- It uses `deque` as its underlying container.
- It follows Last In First Out (LIFO) Principle.

```cpp
#include <stack>  // Preprocessor directive
```

```cpp
stack <int> st = {1, 5, 9, 4};  // ❌ can not initialize like this
stack <int> st;  // ✅ declared and then pushed
```

> 📝 NOTE : Non sequential container adapter cannot have direct initialisation.

Stack methods

- `st.push()`
- `st.emplace()`
- `st.pop()`
- `st.top()`
- `st.size()`
- `st.empty()`
- `st.swap()`

> 📝 NOTE : Direct random access in stack is not possible

<br>

## 🐦‍🔥 QUEUE

It is also a non-sequential container adapter, it uses the `deque` for its implementation.
It follows the principle of FIFO (First In First Out).

```cpp
#include <queue>  // Preprocessor directive
```

```cpp
queue <int> que = {1, 5, 9, 4};  // ❌ can not initialize like this
queue <int> que;  // ✅ declared and then pushed
```

Stack methods

- `que.push()`
- `que.emplace()`
- `que.front()`
- `que.back()`
- `que.pop()`
- `que.size()`
- `que.empty()`
- `que.swap()`

<br>

## 🐦‍🔥 PRIORITY QUEUE

A priority queue is like a queue, but instead of FIFO, elements are retrieved according to priority (largest or smallest value first by default). It is implemented on the minHeap or MaxHeap(default).

```cpp
#include <queue>  // Preprocessor directive same as queue
```

```cpp
vector<int> v = {1,2,3,4}
priority_queue <int> pq(v.begin(), v.end());  // Can be constructed from an underlying container
```

Queue Methods

- `que.push()` // O(logn)
- `que.emplace()` // O(logn)
- `que.front()`
- `que.back()`
- `que.pop()` // O(logn)
- `que.size()`
- `que.empty()`
- `que.swap()`

<br>

## 🐦‍🔥 MAP

It is an associative container in STL.
Stores key–value pairs (like a dictionary in Python).
Keys are unique and automatically sorted in ascending order (by default).
Internally implemented as a Red-Black Tree/ self balencing Tree

```cpp
#include <map>  // Preprocess
```

```cpp
map<string, int> mp;
  mp["MA101"] = 92;
  mp["CS101"] = 95;
  mp["HS101"] = 98;
  mp["MA101"] = 95;  // if key already exist then it is updated
  mp.insert({"EC101", 99});
```

map Methods

- `mp.find(key)` // returns iterator to the key if found else mp.end() is returned
- `mp.size()`
- `mp.insert({key, value})` // O(logn)
- `mp.emplace(key, value)` // O(logn)
- `mp.count()` // O(logn)
- `mp.erase()` // O(logn)
- `que.empty()`
- `que.swap()`

## 🔥 Multimap

It allows multiple same keys, but we can not use [ ] to access the element.

```cpp
multimap<string, int> mp;
```

```cpp
  mp.emplace("CS101", 99);
  mp.emplace("CS101", 99);
  mp.emplace("CS101", 99);
  mp.size();   // 3
  mp.erase("CS101"); // deletes all copies
  mp.size();   // 0
  mp.erase(mp.find("CS101")); // deletes only the first copy found
```

## 🔥 Unordered Map

It has `unique keys` but not sorted in order
unordered_map is an associative container that stores data in key–value pairs, just like map, but `without any order`.

- It is the Hash Table in STL

```cpp
#include <unordered_map>  // preprocessor directive
```

```cpp
unordered_map<string, int> mp;
```

Unordered Map Methods

INSERT

- `mp.insert({key, value})` // O(1)
- `mp.emplace(key, value)` // O(1)

```cpp
mp[1] = "One";
mp.insert({2, "Two"});
mp.emplace(3, "Three");
```

SEARCH

- `mp.find(key)` // returns iterator to the key if found else mp.end() is returned

```cpp
cout << it->first;   // key
cout << it->second;  // value
```

- `mp.count()` // count how many time key exist, here 0/1 - O(1)

DELETE

- `mp.erase()` // O(1)

```cpp
mp.erase(1);      // erase by key
mp.erase(it);     // erase by iterator
```

- `mp.clear()` // remove all
- `mp.empty()` // Bool is empty
- `mp.size()`
- `mp.swap()`

<br>

## 🐦‍🔥 SET

It is a container which store unique value in sorted order.
All methods have O(log(n)) complexity
It is implemented using red-black tree

```cpp
#include <set>  // preprocessor directive
```

```cpp
  set<int> s;   // ascending order
  set<int, greater<int>> s2; // descending order
```

Set Methods

- `s.insert(val)`
- `s.insert({x,y,z})`
- `s.emplace(val)`
- `s.erase(x)`
- `s.erase(it)`
- `s.size()`
- `s.empty()`
- `s.clear()` deletes all values
- `s.find(x)` returns iterator (end if not found)
- `s.count(x)` returns one if element present else 0
- `s.begin()`
- `s.end()`
- `s.lower_bound(x)` First lower_bound(x), “first element not less than x (≥ x)
- `s.lower_bound(x)` First element > x upper_bound(x), “first element greater than x (> x)

## 🔥 MultiSet

It allows storing same element multiple time.

```cpp
multiset<int> ms;
```

## 🔥 Unordered Set

It allow storing unique values but not in sorted order.
Implementation is done using the tree so can not access through the index.

```cpp
#include <unordered_set>  // preprocessor directive
```

```cpp
unordered_set<int> us;
```

Searching, inserting, deleting take `O(1)` complexity.
No lower bound or upper bound.

<br>

## 🐦‍🔥 SORTING

Sorting Method

- `sort(arr, arr + n)` // sort the n elements of the array
- `sort(vect.begin(), vect.end())` // sort the vector
- `sort(arr, arr + n, greater<int>())` // sort the array in descending order

```cpp
bool comparator(pair<int, int> p1, pair<int, int> p2) {
  if (p1.second < p2.second) return true;
  else return false;
}

int main() {
  vector<pair<int, int>> v = { {2, 3}, {5, 6}, {1, 9}, {10, 1} };

  sort(v.start(), v.end()); // sorts on the basis of first element
  sort(v.start(), v.end(), comparator); // sorts on the basis of custom logic
}
```

<br>

## 🐦‍🔥 REVERSE

Sorting Method

- `reverse(arr, arr + n)` // reverse the n elements of the array
- `sort(vect.begin(), vect.end())` // reverse the vector
- `sort(vect.begin() + 2, vect.begin() + 5)` // reverse the subvector of a vector

<br>

## 🐦‍🔥 OTHER ALGORITHMS

## 🔥 max and min

- `max(4,5)` // return max = 5
- `min(4,5)` // return min = 4

## 🔥 swap

- `swap(arr[i], arr[ i + 1])` // swaps the value

## 🔥 max_element and min_element

- `max_element(vect.begin(), vect.end())` // returns iterator to the max element of the vector
- `*(min_element(vect.begin(), vect.end()))` // return min element of the vector

## 🔥 Binary Search

- `binary_search(vect.begin(), vect.end(), target)` // returns bool for search result

## 🔥 fill

- `fill(vis.begin(), vis.end(), 0)` // it fill same value in a range

<br>
<br>

# 🐦‍🔥 OBJECT ORIENTED PROGRAMMING

## 🐦‍🔥 What is OOPS?

Object Oriented Programming (OOPS) is a programming paradigm based on **objects** that contain:

- **Data** (variables)
- **Behavior** (functions)

C++ supports OOPS to make programs:

- Modular
- Reusable
- Secure
- Easy to maintain

## 🐦‍🔥 Key Concepts of OOPS

1. Class
2. Object
3. Encapsulation
4. Abstraction
5. Inheritance
6. Polymorphism
7. Dynamic Binding
8. Message Passing

<br>

## 🐦‍🔥 CLASS

A **class** is a user-defined data type that acts as a blueprint for creating objects.

It defines the data members (variables) and member functions (methods) that represent the properties and behavior of an entity.

A class does not occupy memory until an object of the class is created.

```cpp
class Student {
  public:
    // Properties or attributes
    string name;
    int roll;

    // methods
    void display() {
      cout << roll << " " << name << endl;
    }
};
```

<br>

## 🐦‍🔥 OBJECTS

An object is a real-world entity and an instance of a class.

It represents the actual implementation of a class and occupies memory.

```cpp
int main(){
  Student s1;
  Student s2;
  return 0;
}
```

<br>

## 🐦‍🔥 ACCESS MODIFIERS

C++ has three access modifiers:

- public
- private
- protected

| Modifier  | Class | Subclass | Outside |
| :-------- | :---: | :------: | :-----: |
| public    |  ✅  |    ✅    |   ✅   |
| protected |  ✅  |    ✅    |   ❌   |
| private   |  ✅  |    ❌    |   ❌   |

<br>

> 📝 NOTE
>
> - Members are private by default
> - Access through external file is not possible like in java
> - For private members we define the public getter and setter functions to access them

<br>

## 🐦‍🔥 ENCAPSULATION

Encapsulation is wrapping up of data (variables) and methods (member functions) into a single unit (class) and restricts direct access to the data using access modifiers.

`Data hiding + Abstraction = Encapsulation`

|      Encapsulation      |       Data Hiding       |
| :---------------------: | :---------------------: |
| Wrapping data + methods | Restricting data access |
|      Broader Scope      |     Narrower Scope     |

♦️ Real Life Analogy
Think of a capsule (medicine) 💊

- Inside → chemicals (data)
- Outside → coating (methods)
- You cannot access chemicals directly

```cpp
class BankAccount {
private:
    double balance;   // hidden data

public:
    double getBalance() {
        return balance;
    } // getter

    void setBalance(double b) {
        if (b >= 0)
            balance = b;
    } // setter

};

int main() {
    BankAccount acc;
    acc.setBalance(5000);
    cout << acc.getBalance();
}
```

<br>

## 🐦‍🔥 CONSTRUCTORS

A **constructor** is a special member function that is automatically called when an object of a class is created.

### 🌟 Key Properties:

- Same name as the class.
- No return type (not even `void`).
- Usually declared in the `public` section.
- Automatically invoked on object creation.

<br>

### 1️⃣ Default Constructor

Constructor with no parameters. If no constructor is defined, the compiler provides a default one.

```cpp
class Car {
public:
    string brand;
    Car() {
        brand = "Unknown";
    }
};
```

<br>

### 2️⃣ Parameterized Constructor

Constructor that accepts arguments to initialize member variables with specific values.

```cpp
class Car {
public:
    string brand;
    int speed;

    Car(string b, int s) {
        brand = b;
        speed = s;
    }
};

int main() {
    Car c1("BMW", 240);
}
```

<br>

### 3️⃣ Copy Constructor

Used to initialize an object using another object of the same class.

- **Syntax:** `ClassName(const ClassName &obj)`
- Passed by reference `&` to prevent infinite recursion.

```cpp
class Car {
public:
    string brand;
    Car(string b) : brand(b) {}

    // Copy Constructor
    Car(const Car &c) {
        brand = c.brand;
    }
};

int main() {
    Car c1("Audi");
    Car c2 = c1; // Calls copy constructor
}
```

<br>

### 4️⃣ Shallow Copy vs Deep Copy

| Feature            | Shallow Copy                                      | Deep Copy                                    |
| :----------------- | :------------------------------------------------ | :------------------------------------------- |
| **Pointers** | Copies pointer values (both point to same memory) | Allocates new dynamic memory and copies data |
| **Default**  | Done by default copy constructor                  | Must be explicitly defined by programmer     |
| **Issue**    | Double-free crash when destructor runs            | Safe and independent objects                 |

```cpp
class Student {
public:
    int* cgpa;
    Student(int c) {
        cgpa = new int(c);
    }
    // Deep Copy Constructor
    Student(const Student &s) {
        cgpa = new int(*s.cgpa);
    }
    ~Student() {
        delete cgpa;
    }
};
```

<br>

### 5️⃣ Constructor Initializer List

More efficient way to initialize data members before the constructor body executes.

```cpp
class Point {
    int x, y;
public:
    Point(int a, int b) : x(a), y(b) {} // Initializer list
};
```

<br>

## 🐦‍🔥 DESTRUCTOR

A **destructor** is a special member function that is automatically called when an object goes out of scope or is explicitly deleted with `delete`.

### 🌟 Key Properties:

- Same name as the class preceded by a tilde (`~`).
- No return type, takes no parameters (cannot be overloaded).
- Only **one** destructor per class.
- Used to deallocate dynamic memory and release resources (files, locks).
- Called in **reverse order** of constructor execution.

```cpp
class Demo {
public:
    Demo() { cout << "Constructor called\n"; }
    ~Demo() { cout << "Destructor called\n"; }
};

int main() {
    Demo d1; // Constructor runs
} // d1 goes out of scope -> Destructor runs automatically
```

<br>

## 🐦‍🔥 `this` POINTER

`this` is an implicit pointer available in all non-static member functions that holds the memory address of the current object.

### 🌟 Common Uses:

1. Resolving name conflict between parameters and member variables.
2. Returning reference to the current object for method chaining.

```cpp
class Rectangle {
    int length, width;
public:
    Rectangle(int length, int width) {
        this->length = length;
        this->width = width;
    }

    Rectangle& setLength(int l) {
        this->length = l;
        return *this; // Method chaining
    }
};
```

<br>

## 🐦‍🔥 INHERITANCE

Inheritance is a mechanism where a new class (**Derived / Child class**) acquires properties and behaviors of an existing class (**Base / Parent class**).

- **Purpose:** Code Reusability, Extensibility, and establishing `is-a` relationship.

```cpp
// Syntax
class DerivedClass : access_specifier BaseClass {
    // derived class members
};
```

<br>

### 🛡️ Modes of Inheritance (Access Table)

| Base Member             | `public` Inheritance | `protected` Inheritance | `private` Inheritance |
| :---------------------- | :--------------------: | :-----------------------: | :---------------------: |
| **`public`**    |       `public`       |       `protected`       |       `private`       |
| **`protected`** |     `protected`     |       `protected`       |       `private`       |
| **`private`**   |    ❌ Not Inherited    |     ❌ Not Inherited     |    ❌ Not Inherited    |

<br>

### 🌿 Types of Inheritance

#### 1. Single Inheritance

One base class $\rightarrow$ One derived class.

```cpp
class Animal { public: void eat() { cout << "Eating"; } };
class Dog : public Animal { public: void bark() { cout << "Barking"; } };
```

#### 2. Multilevel Inheritance

Class derived from another derived class (Grandparent $\rightarrow$ Parent $\rightarrow$ Child).

```cpp
class A {};
class B : public A {};
class C : public B {};
```

#### 3. Multiple Inheritance

One derived class inherits from more than one base class.

```cpp
class Engine { public: void start() {} };
class Body { public: void assemble() {} };
class Car : public Engine, public Body {};
```

> 📝 NOTE: **Ambiguity in Multiple Inheritance**
> When two base classes have a function with the same name, use the **Scope Resolution Operator (`::`)**:
> `car.Engine::start();`

#### 4. Hierarchical Inheritance

Multiple derived classes inherit from a single base class.

```cpp
class Shape {};
class Circle : public Shape {};
class Rectangle : public Shape {};
```

#### 5. Hybrid Inheritance & The Diamond Problem

A combination of two or more inheritance types.

```
       A
      / \
     B   C
      \ /
       D
```

- **Diamond Problem:** `D` receives two duplicate copies of `A` through `B` and `C`, causing ambiguity.
- **Solution:** Use **`virtual` base class**.

```cpp
class A { public: int val; };
class B : virtual public A {};
class C : virtual public A {};
class D : public B, public C {}; // Only 1 shared copy of A exists in D
```

<br>

## 🐦‍🔥 POLYMORPHISM

Polymorphism means **"many forms"** — the ability of a message or function to be processed in different ways.

```
                    Polymorphism
                   /            \
       Compile-Time              Run-Time
      (Static Binding)        (Dynamic Binding)
       /            \                 |
Function        Operator          Virtual
Overloading    Overloading       Functions
```

<br>

### 1️⃣ Compile-Time Polymorphism (Static Binding)

Function call is resolved at compile time. Faster execution.

#### A. Function Overloading

Same function name with different parameter count or types.

```cpp
class Math {
public:
    int add(int a, int b) { return a + b; }
    double add(double a, double b) { return a + b; }
    int add(int a, int b, int c) { return a + b + c; }
};
```

#### B. Operator Overloading

Giving special meaning to an existing C++ operator when applied to user-defined data types.

```cpp
class Complex {
public:
    int real, imag;
    Complex(int r = 0, int i = 0) : real(r), imag(i) {}

    // Overload '+' operator
    Complex operator+(const Complex &obj) {
        return Complex(real + obj.real, imag + obj.imag);
    }
};

int main() {
    Complex c1(3, 4), c2(1, 2);
    Complex c3 = c1 + c2; // Calls operator+
}
```

<br>

### 2️⃣ Run-Time Polymorphism (Dynamic Binding)

Function call is resolved at runtime using base class pointers / references and `virtual` functions.

#### A. Function Overriding

A derived class provides a specific implementation of a function already defined in its base class.

#### B. Virtual Functions

A member function in the base class declared with the `virtual` keyword, overridden in derived classes, resolved at runtime via **vtable** and **vptr**.

```cpp
class Base {
public:
    virtual void show() {
        cout << "Base show\n";
    }
    virtual ~Base() {} // Virtual destructor is essential!
};

class Derived : public Base {
public:
    void show() override {
        cout << "Derived show\n";
    }
};

int main() {
    Base* ptr = new Derived();
    ptr->show(); // Output: "Derived show" (Runtime polymorphism)
    delete ptr;
}
```

> 📝 NOTE: **Virtual Destructor**
> If you delete a derived class object through a base class pointer (`Base* b = new Derived(); delete b;`), the base class destructor must be `virtual` to prevent resource leaks by ensuring derived destructor is called first.

<br>

## 🐦‍🔥 ABSTRACTION

Abstraction means displaying only the essential features of an object and hiding internal implementation details from the outside world.

### 🌟 How to achieve Abstraction in C++:

1. **Using Classes & Access Modifiers:** (`private` / `protected` hide implementation; `public` provides interface).
2. **Using Abstract Classes & Pure Virtual Functions.**

<br>

### 🧩 Pure Virtual Functions & Abstract Classes

- **Pure Virtual Function:** A virtual function with `= 0` and no definition in the base class.
- **Abstract Class:** A class containing at least one pure virtual function. **Cannot be instantiated**.

```cpp
class Shape { // Abstract Class (Interface)
public:
    virtual void draw() = 0; // Pure Virtual Function
};

class Circle : public Shape {
public:
    void draw() override {
        cout << "Drawing Circle\n";
    }
};

int main() {
    // Shape s; // ERROR: Cannot instantiate abstract class
    Shape* s = new Circle();
    s->draw();
    delete s;
}
```

<br>

### ⚖️ Encapsulation vs Abstraction

| Feature             | Encapsulation                            | Abstraction                                     |
| :------------------ | :--------------------------------------- | :---------------------------------------------- |
| **Focus**     | **How** data is stored and bundled | **What** the object does (essential view) |
| **Action**    | Wrapping data + methods into one unit    | Hiding background implementation                |
| **Mechanism** | `private`, `protected`, `public`   | Abstract Classes, Pure Virtual Functions        |
| **Analogy**   | A pill with capsule covering chemicals   | Driving a car without knowing engine details    |

<br>

## 🐦‍🔥 FRIEND FUNCTION & FRIEND CLASS

A `friend` can access the `private` and `protected` members of a class even though it is not a member function/class.

### 1️⃣ Friend Function

```cpp
class Box {
private:
    int width = 10;
    // Friend function declaration
    friend void printWidth(Box b);
};

void printWidth(Box b) {
    cout << "Width: " << b.width << endl; // Allowed!
}
```

### 2️⃣ Friend Class

All member functions of a friend class can access private and protected members.

```cpp
class A {
private:
    int secret = 42;
    friend class B; // B is a friend of A
};

class B {
public:
    void reveal(A a) {
        cout << "Secret: " << a.secret << endl;
    }
};
```

<br>

## 🐦‍🔥 STATIC MEMBERS IN C++

`static` members belong to the class itself, not to individual instances/objects.

### 1️⃣ Static Data Members

- Only **one copy** exists, shared by all objects of the class.
- Must be explicitly defined/initialized outside the class.

### 2️⃣ Static Member Functions

- Can be called without creating an object using `ClassName::function()`.
- Can **only access static data members** and other static functions (cannot use `this` pointer).

```cpp
class Counter {
public:
    static int count; // Declaration

    Counter() {
        count++;
    }

    static void showCount() { // Static function
        cout << "Count: " << count << endl;
    }
};

// Definition outside class is mandatory
int Counter::count = 0;

int main() {
    Counter c1, c2, c3;
    Counter::showCount(); // Output: Count: 3
}
```

<br>
