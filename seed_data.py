"""Starter content. Run `python seed.py` once to load it into MongoDB."""

JOBS = [
    ("Python Developer Intern", "Sample Software Co.", "Remote", "Internship", ["Python", "Flask", "SQL", "REST API", "Git"], "Build and test small backend features with a mentor."),
    ("Frontend Developer Intern", "Sample Web Studio", "Bengaluru", "Internship", ["HTML", "CSS", "JavaScript", "React", "Git"], "Turn designs into responsive pages."),
    ("Data Analyst Intern", "Sample Analytics Ltd.", "Remote", "Internship", ["Python", "SQL", "Excel", "Pandas", "Power BI"], "Clean data and build weekly dashboards."),
    ("Java Backend Developer", "Sample Systems", "Hyderabad", "Full-time", ["Java", "Spring Boot", "MySQL", "REST API", "Git"], "Develop and maintain REST services."),
    ("Full Stack Trainee", "Sample Labs", "Pune", "Full-time", ["JavaScript", "Node.js", "MongoDB", "React", "REST API"], "Work across the frontend and backend of a product."),
    ("Machine Learning Intern", "Sample AI Works", "Remote", "Internship", ["Python", "Machine Learning", "NumPy", "Pandas", "scikit-learn"], "Train and evaluate simple models."),
    ("QA Testing Intern", "Sample Quality Co.", "Chennai", "Internship", ["Selenium", "Manual Testing", "SQL", "Java", "Test Cases"], "Write test cases and automate regression tests."),
    ("DevOps Intern", "Sample Cloud Pvt Ltd", "Remote", "Internship", ["Linux", "Docker", "Git", "CI/CD", "AWS"], "Help maintain build pipelines and deployments."),
]

# topic, question, options, correct index, explanation
APTITUDE = [
    ("Quantitative", "A train 120 m long crosses a pole in 6 seconds. What is its speed in km/h?", ["60", "72", "80", "90"], 1, "120 / 6 = 20 m/s. Multiply by 18/5 to get 72 km/h."),
    ("Quantitative", "If 20% of a number is 45, what is the number?", ["180", "200", "225", "250"], 2, "45 / 0.20 = 225."),
    ("Quantitative", "What is the simple interest on Rs 5,000 at 8% per year for 3 years?", ["Rs 1,000", "Rs 1,200", "Rs 1,500", "Rs 1,600"], 1, "5000 x 8 x 3 / 100 = 1200."),
    ("Quantitative", "What is the average of the first 10 natural numbers?", ["5", "5.5", "6", "10"], 1, "Sum is 55, and 55 / 10 = 5.5."),
    ("Quantitative", "A can finish a job in 10 days and B in 15 days. Working together, how many days do they need?", ["5", "6", "8", "12"], 1, "Per day they do 1/10 + 1/15 = 1/6 of the job, so 6 days."),
    ("Quantitative", "Two numbers are in the ratio 3:5 and their sum is 64. What is the larger number?", ["24", "32", "40", "48"], 2, "Larger = 64 x 5 / 8 = 40."),
    ("Quantitative", "After a 20% discount an item costs Rs 800. What was the original price?", ["Rs 960", "Rs 1,000", "Rs 1,040", "Rs 1,200"], 1, "800 is 80% of the price, so the price is 800 / 0.8 = 1000."),
    ("Reasoning", "Find the next number: 2, 6, 12, 20, 30, ?", ["38", "40", "42", "44"], 2, "The gaps are 4, 6, 8, 10, so the next gap is 12 and 30 + 12 = 42."),
    ("Reasoning", "If CAT is coded as 3120 (using letter positions), how is DOG coded?", ["4157", "4167", "3157", "4147"], 0, "D=4, O=15, G=7, which gives 4157."),
    ("Reasoning", "Which one is the odd one out?", ["Apple", "Banana", "Carrot", "Mango"], 2, "Carrot is a vegetable. The others are fruits."),
    ("Reasoning", "Pointing to a man, Riya says: He is the son of my mother's only brother. How is the man related to Riya?", ["Brother", "Cousin", "Uncle", "Nephew"], 1, "Her mother's brother is her maternal uncle, and his son is her cousin."),
    ("Reasoning", "A man walks 5 km north, then 3 km east, then 5 km south. How far is he from the start?", ["3 km", "5 km", "8 km", "13 km"], 0, "The north and south legs cancel out, so only the 3 km east remains."),
    ("Reasoning", "Find the next number: 1, 4, 9, 16, 25, ?", ["30", "36", "49", "64"], 1, "These are square numbers, and the next is 6 squared = 36."),
    ("Reasoning", "All dogs are animals. All animals are living beings. Conclusion: all dogs are living beings. Is it:", ["True", "False", "Cannot be determined", "Partly true"], 0, "The two statements chain together, so the conclusion follows."),
    ("Verbal", "Choose the synonym of ABUNDANT.", ["Scarce", "Plentiful", "Rare", "Tiny"], 1, "Abundant means existing in large quantities, the same as plentiful."),
    ("Verbal", "Choose the antonym of EXPAND.", ["Grow", "Increase", "Shrink", "Stretch"], 2, "Shrink means to become smaller, the opposite of expand."),
    ("Verbal", "Fill in the blank: She ___ to college every day.", ["go", "goes", "going", "gone"], 1, "A singular subject in the present tense takes goes."),
    ("Verbal", "Choose the correct spelling.", ["Accomodate", "Accommodate", "Acommodate", "Acomodate"], 1, "Accommodate has a double c and a double m."),
    ("Verbal", "What does the idiom 'break the ice' mean?", ["Start a conversation in an awkward setting", "Destroy something frozen", "Get very angry", "Run away quickly"], 0, "It means to ease tension at the start of a social situation."),
    ("Verbal", "Fill in the blank: Neither of the two answers ___ correct.", ["is", "are", "were", "be"], 0, "Neither is treated as singular, so it takes is."),
    ("Verbal", "Choose the passive voice of: The chef cooked the meal.", ["The meal was cooked by the chef", "The meal is cooked by the chef", "The meal has cooked by the chef", "The chef was cooked by the meal"], 0, "Simple past active becomes was + past participle in the passive."),
]

CODING = [
    ("Two Sum", "Easy", "Arrays", "Given a list of integers nums and an integer target, return the indices of the two numbers that add up to target. Exactly one solution exists and you may not use the same element twice.", "Input: nums = [2, 7, 11, 15], target = 9\nOutput: [0, 1]", "2 <= len(nums) <= 10000"),
    ("Reverse a String", "Easy", "Strings", "Write a function that reverses a string without using a built-in reverse function.", "Input: \"hello\"\nOutput: \"olleh\"", "0 <= len(s) <= 100000"),
    ("Palindrome Check", "Easy", "Strings", "Return true if a string reads the same forwards and backwards. Ignore case and non-alphanumeric characters.", "Input: \"A man, a plan, a canal: Panama\"\nOutput: true", "len(s) <= 200000"),
    ("FizzBuzz", "Easy", "Basics", "Given n, return a list of strings for 1..n. Use \"Fizz\" for multiples of 3, \"Buzz\" for multiples of 5, \"FizzBuzz\" for both, otherwise the number as a string.", "Input: n = 5\nOutput: [\"1\", \"2\", \"Fizz\", \"4\", \"Buzz\"]", "1 <= n <= 10000"),
    ("Valid Parentheses", "Medium", "Stack", "Given a string containing only ()[]{} characters, return true if the brackets are closed in the correct order.", "Input: \"([]{})\"\nOutput: true\nInput: \"(]\"\nOutput: false", "1 <= len(s) <= 10000"),
    ("Binary Search", "Medium", "Searching", "Given a sorted list of integers and a target, return the index of the target or -1 if it is not present. Your solution must run in O(log n).", "Input: nums = [-1, 0, 3, 5, 9, 12], target = 9\nOutput: 4", "1 <= len(nums) <= 100000"),
    ("Maximum Subarray", "Medium", "Dynamic Programming", "Find the contiguous subarray with the largest sum and return that sum.", "Input: [-2, 1, -3, 4, -1, 2, 1, -5, 4]\nOutput: 6 (subarray [4, -1, 2, 1])", "1 <= len(nums) <= 100000"),
    ("Merge Two Sorted Lists", "Hard", "Linked Lists", "Merge two sorted linked lists into one sorted linked list and return its head. Do it by relinking the existing nodes without creating new ones.", "Input: 1->2->4 and 1->3->4\nOutput: 1->1->2->3->4->4", "0 <= length of each list <= 50"),
]