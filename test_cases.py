import json
import requests
from typing import Dict, List

class HousePriceAPITester:
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.headers = {"Content-Type": "application/json"}
        self.test_cases = [
            {
                "name": "Standard Bay Area House",
                "input": {
                    "longitude": -122.23,
                    "latitude": 37.88,
                    "housing_median_age": 41.0,
                    "total_rooms": 880.0,
                    "total_bedrooms": 129.0,
                    "population": 322.0,
                    "households": 126.0,
                    "median_income": 8.3252,
                    "ocean_proximity": "NEAR BAY"
                }
            },
            {
                "name": "Expensive SF Property",
                "input": {
                    "longitude": -122.45,
                    "latitude": 37.77,
                    "housing_median_age": 52.0,
                    "total_rooms": 1250.0,
                    "total_bedrooms": 200.0,
                    "population": 580.0,
                    "households": 185.0,
                    "median_income": 12.5,
                    "ocean_proximity": "NEAR BAY"
                }
            },
            {
                "name": "Inland Property",
                "input": {
                    "longitude": -118.25,
                    "latitude": 34.05,
                    "housing_median_age": 35.0,
                    "total_rooms": 950.0,
                    "total_bedrooms": 145.0,
                    "population": 425.0,
                    "households": 140.0,
                    "median_income": 6.2,
                    "ocean_proximity": "INLAND"
                }
            },
            
  {
    "name": "Coastal Property",
    "input": {
      "longitude": -122.23,
      "latitude": 37.88,
      "housing_median_age": 41.0,
      "total_rooms": 880.0,
      "total_bedrooms": 129.0,
      "population": 322.0,
      "households": 126.0,
      "median_income": 8.3252,
      "ocean_proximity": "NEAR BAY"
    }
  }

        ]
        
    def save_test_cases(self, filename: str = "test_cases.json"):
        """Save test cases to a JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.test_cases, f, indent=4)
        print(f"Test cases saved to {filename}")
    
    def load_test_cases(self, filename: str = "test_cases.json"):
        """Load test cases from a JSON file"""
        with open(filename, 'r') as f:
            self.test_cases = json.load(f)
        print(f"Loaded {len(self.test_cases)} test cases from {filename}")
    
    def run_tests(self):
        """Run all test cases and print results"""
        print("Running test cases...")
        print("-" * 50)
        
        for case in self.test_cases:
            print(f"Test case: {case['name']}")
            try:
                response = requests.post(
                    f"{self.base_url}/predict",
                    headers=self.headers,
                    json=case['input']
                )
                print(f"Status Code: {response.status_code}")
                print(f"Response: {json.dumps(response.json(), indent=2)}")
            except Exception as e:
                print(f"Error: {str(e)}")
            print("-" * 50)

if __name__ == "__main__":
    # Initialize tester
    tester = HousePriceAPITester()
    
    # Save test cases to file
    tester.save_test_cases()
    
    # Make sure Flask server is running
    print("Ensure Flask server is running on http://localhost:5000")
    input("Press Enter to continue...")
    
    # Run all test cases
    tester.run_tests()