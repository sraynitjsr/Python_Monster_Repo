import tracemalloc
from array import array


# 1. Right Data Structure
def right_data_structure():
    print("\n1. Right Data Structure")

    numbers = array('i', range(10))
    print(numbers)


# 2. Lazy Processing
def lazy_processing():
    print("\n2. Lazy Processing")

    with open("sample.txt", "w") as f:
        for i in range(5):
            f.write(f"Line {i}\n")

    with open("sample.txt", "r") as f:
        for line in f:
            print(line.strip())


# 3. Generator Example
def generator_example():
    print("\n3. Generator Example")

    squares = (x * x for x in range(10))

    for value in squares:
        print(value, end=" ")

    print()


# 4. Avoid Unnecessary Copies
def avoid_copies():
    print("\n4. Avoid Unnecessary Copies")

    numbers = [1, 2, 3, 4, 5]

    for num in numbers:
        print(num, end=" ")

    print()


# 5. Release Memory
def release_memory():
    print("\n5. Release Memory")

    large_list = [i for i in range(100000)]

    print("Large list created.")

    del large_list

    print("Memory released.")


# 6. Avoid Redundant Data
def avoid_redundancy():
    print("\n6. Avoid Redundant Data")

    country = "India"

    students = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]

    print("Country:", country)
    print(students)


# 7. Streaming Data
def streaming_example():
    print("\n7. Streaming Example")

    def numbers():
        for i in range(5):
            yield i

    for value in numbers():
        print(value)


# 8. Reuse Objects
def reuse_objects():
    print("\n8. Reuse Objects")

    temp = []

    for i in range(3):
        temp.clear()
        temp.append(i)
        print(temp)


# 9. Compact Data Types
def compact_data_types():
    print("\n9. Compact Data Types")

    ages = array('B', [18, 20, 22, 24])

    print(ages)


# 10. Measure Memory
def measure_memory():
    print("\n10. Measure Memory")

    current, peak = tracemalloc.get_traced_memory()

    print(f"Current Memory : {current / 1024:.2f} KB")
    print(f"Peak Memory    : {peak / 1024:.2f} KB")


def main():
    tracemalloc.start()

    right_data_structure()
    lazy_processing()
    generator_example()
    avoid_copies()
    release_memory()
    avoid_redundancy()
    streaming_example()
    reuse_objects()
    compact_data_types()
    measure_memory()

    tracemalloc.stop()


if __name__ == "__main__":
    main()
