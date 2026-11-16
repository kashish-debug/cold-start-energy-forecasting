#include<iostream>
using namespace std;

int main(){
    int n;
    int arr[n];
    cout << "Enter size of array: ";
    cin >> n;

    for(int i=0; i<=n-1; i++){
        cin >> arr[i];
    }

    for(int i=0; i<=n-1; i++){
        cout << arr[i] << " ";
    }
}