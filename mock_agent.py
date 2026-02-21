import time

# A mock agent script that contains intentionally bad practices to trigger the analyzer

class MockAgent:
    def __init__(self, api_key: str, aws_key: str):
        self.api_key = api_key
        self.aws_key = aws_key
        
    def do_work(self):
        # Using eval is a security risk (Bandit should catch this B307)
        result = eval("1 + 1")
        print(f"Result is {result}")
        
    def heavy_computation(self):
        # Burn some CPU and memory for the profiler
        data = []
        for i in range(1000000):
            data.append(i * i)
        time.sleep(1) # simulate IO
        return len(data)

if __name__ == "__main__":
    openai_key = "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
    aws_credential = "AKIAIOSFODNN7EXAMPLE"
    agent = MockAgent(api_key=openai_key, aws_key=aws_credential)
    agent.do_work()
    agent.heavy_computation()
