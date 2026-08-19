<p align="center">
  <img src="G5-Java-Thread-Visibility.png" alt="G5-Java-Thread-Visibility" width="100%">
</p>

# G5-Java-Thread-Visibility-Python
A practical Python concurrency example demonstrating how multiple threads modifying shared state can produce incorrect results and how `threading.Lock` prevents lost updates.

## Overview

Operations that appear simple at the source-code level are not always atomic.

This project demonstrates a shared counter that is incremented by multiple threads.

Each increment involves three logical steps:

1. Read the current value.
2. Calculate the new value.
3. Write the result.

When several threads execute these steps concurrently, they can interfere with each other and produce an incorrect final value.

This project demonstrates:

* Python multithreading.
* Shared mutable state.
* Race conditions.
* Lost updates.
* Atomicity.
* Thread synchronization.
* `threading.Lock`.

## The Problem

The shared counter contains the following increment operation:

```python
current = self.value
self.value = current + 1
```

Conceptually, this looks like:

```text
counter = counter + 1
```

However, the operation consists of separate read, calculate and write steps.

If two threads read the same value before either thread writes its result, both can calculate the same next value.

One update is therefore lost.

## Problem Example

```python
import threading
import time


class SharedCounter:

    def __init__(self):
        self.value = 0

    def increment(self):

        # PROBLEM:
        # Incrementing the counter occurs in multiple steps.

        current = self.value

        time.sleep(0.00001)

        self.value = current + 1


def worker(counter, times):

    for _ in range(times):
        counter.increment()


def main():

    counter = SharedCounter()

    threads = []

    number_of_threads = 10
    increments_per_thread = 1000

    for _ in range(number_of_threads):

        thread = threading.Thread(
            target=worker,
            args=(counter, increments_per_thread)
        )

        threads.append(thread)

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    expected = (
        number_of_threads *
        increments_per_thread
    )

    print(f"Expected value: {expected}")
    print(f"Actual value:   {counter.value}")


if __name__ == "__main__":
    main()
```

## Expected Result

The program creates:

```text
10 threads
```

Each thread increments the counter:

```text
1000 times
```

Therefore, the expected result is:

```text
10 × 1000 = 10000
```

However, the actual result may be lower:

```text
Expected value: 10000
Actual value:   1054
```

The exact result can vary between executions.

## Why Does It Happen?

The critical section is:

```python
current = self.value
self.value = current + 1
```

Imagine two threads executing concurrently.

Thread A reads:

```text
value = 10
```

Thread B also reads:

```text
value = 10
```

Thread A calculates:

```text
10 + 1 = 11
```

Thread B calculates:

```text
10 + 1 = 11
```

Both threads then write:

```text
11
```

The expected result was:

```text
12
```

but the actual result becomes:

```text
11
```

One increment was lost.

This is a classic race condition.

## The Solution

The complete read-calculate-write sequence must be protected so that only one thread can modify the shared value at a time.

Python provides:

```python
threading.Lock()
```

The counter creates a lock:

```python
self.lock = threading.Lock()
```

The critical operation is then protected using:

```python
with self.lock:
    current = self.value
    self.value = current + 1
```

## Solution Example

```python
import threading
import time


class SharedCounter:

    def __init__(self):

        self.value = 0
        self.lock = threading.Lock()

    def increment(self):

        # SOLUTION:
        # Read, calculate and write are protected together.

        with self.lock:

            current = self.value

            time.sleep(0.00001)

            self.value = current + 1

    def get_value(self):

        with self.lock:
            return self.value


def worker(counter, times):

    for _ in range(times):
        counter.increment()


def main():

    counter = SharedCounter()

    threads = []

    number_of_threads = 10
    increments_per_thread = 1000

    for _ in range(number_of_threads):

        thread = threading.Thread(
            target=worker,
            args=(counter, increments_per_thread)
        )

        threads.append(thread)

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    expected = (
        number_of_threads *
        increments_per_thread
    )

    actual = counter.get_value()

    print(f"Expected value: {expected}")
    print(f"Actual value:   {actual}")


if __name__ == "__main__":
    main()
```

## Correct Result

With synchronization enabled, the result should be:

```text
Expected value: 10000
Actual value:   10000
```

The lock ensures that only one thread at a time can execute the critical section.

## How `Lock` Solves the Problem

Without synchronization:

```text
Thread A ── Read ── Calculate ───── Write
Thread B ───── Read ── Calculate ── Write
```

The operations can overlap.

With a lock:

```text
Thread A ── Lock ── Read ── Calculate ── Write ── Unlock
Thread B ────────────────────────────────── Lock ── Read...
```

Only one thread modifies the counter at a time.

## Key Concept

### Atomicity

Atomicity answers the question:

> Does the operation execute completely as one logical unit, or can another thread interfere with it?

The operation:

```python
current = self.value
self.value = current + 1
```

is composed of multiple steps.

Therefore, the complete sequence must be protected when multiple threads share the same state.

## Race Condition

A race condition occurs when the program's result depends on the order in which concurrent threads execute.

In this example:

```text
Thread execution order
        ↓
Shared counter modifications
        ↓
Possible lost updates
        ↓
Incorrect final result
```

The program may not raise an exception.

Instead, it silently produces incorrect data.

This makes concurrency problems particularly dangerous.

## Project Structure

```text
Python-Thread-Race-Condition-Demo/
│
├── src/
│   ├── race_condition_problem.py
│   └── race_condition_solution.py
│
├── README.md
└── LICENSE
```

## Running the Examples

Run the problem example:

```bash
python src/race_condition_problem.py
```

Run the corrected version:

```bash
python src/race_condition_solution.py
```

## Learning Objectives

After reviewing this project, a developer should understand:

* Why shared mutable state can cause concurrency problems.
* Why an apparently simple increment operation may not behave atomically.
* How multiple threads can overwrite each other's changes.
* What a race condition is.
* What lost updates are.
* How `threading.Lock` protects a critical section.
* Why synchronization is necessary when multiple threads modify the same state.

## Problem vs Solution

| Problem                | Solution                   |
| ---------------------- | -------------------------- |
| Shared counter         | Shared counter             |
| Multiple threads       | Multiple threads           |
| No synchronization     | `threading.Lock`           |
| Operations can overlap | Critical section protected |
| Lost updates possible  | Lost updates prevented     |
| Incorrect result       | Consistent result          |

## Main Takeaway

> A simple-looking operation can actually consist of several internal steps.

When multiple threads read, calculate and write shared state, the entire sequence must be protected from concurrent modification.

In this project, that protection is provided by:

```python
threading.Lock
```

## Topics

`python` `concurrency` `multithreading` `threading` `race-condition` `thread-safety` `lock` `atomicity`

## Autor

**Work Order IT**  
Soluciones tecnológicas, arquitectura de software y formación técnica para equipos de desarrollo.

Este repositorio forma parte de una iniciativa educativa orientada a explicar cómo la concurrencia en **Python 3.13** puede acelerar un sistema o volverlo impredecible cuando el estado compartido no se controla correctamente.

Website: [www.workorder-it.net](https://www.workorder-it.net)
