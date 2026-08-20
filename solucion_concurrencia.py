import threading
import time


class SharedCounter:
    def __init__(self):
        self.value = 0
        self.lock = threading.Lock()

    def increment(self):
        # SOLUCIÓN:
        # La lectura, el cálculo y la escritura quedan protegidos juntos.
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

    expected = number_of_threads * increments_per_thread
    actual = counter.get_value()

    print(f"Valor esperado: {expected}")
    print(f"Valor real: {actual}")


if __name__ == "__main__":
    main()
