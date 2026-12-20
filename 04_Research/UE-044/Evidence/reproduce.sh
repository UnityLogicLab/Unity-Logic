set -eu
for path in . extra fine; do
 (cd "$path"; g++ -O3 -std=c++17 model.cpp -o model; ./model)
done
python summary.py
python verify.py
python figure.py
