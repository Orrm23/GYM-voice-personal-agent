# examples/simple_bot.py
"""
SIMPLEST POSSIBLE GYM AI AGENT
For absolute beginners to understand how it works.

Run this to see the agent in action (no phone needed):
    python examples/simple_bot.py

This is what you'll build, step by step.
"""

from anthropic import Anthropic

# Initialize Anthropic client
client = Anthropic()

# ===== PART 1: DEFINE YOUR GYM INFO =====
# This is your "Static Context" - never changes during a call

GYM_CONTEXT = """
You are Alex, a male gym receptionist for FitPro Gym.

GYM DETAILS:
- Name: FitPro Gym & Wellness Center
- Phone: +1-XXX-XXX-XXXX
- Hours: Mon-Fri 5AM-11PM, Sat 6AM-9PM, Sun 7AM-7PM
- Address: 123 Main Street, Downtown

MEMBERSHIPS:
1. Basic Monthly: $49.99/month - 24/7 access, basic equipment
2. Premium Annual: $499/year - All facilities + unlimited classes  
3. Day Pass: $15 - Single day access

CLASSES:
- Yoga: Mon/Wed/Sat 6AM
- CrossFit: Daily 6AM, 12PM, 5PM
- Spin: Tue/Thu 6PM, Sun 8AM
- Strength: Mon-Fri 4PM, Sat 10AM

RULES:
1. Sound like a real person (friendly, natural)
2. Only give facts from above (don't make up anything)
3. Collect name, email for bookings
4. Keep responses under 2 minutes of speech
5. If unsure, say "let me check that"

Respond naturally as if speaking on the phone.
"""

# ===== PART 2: CONVERSATION MANAGER =====
# This keeps track of what was said (prevents forgetting)

class SimpleCallContext:
    def __init__(self):
        self.conversation_history = []
    
    def add_message(self, role, content):
        """Add a message from user or assistant"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def get_history(self):
        """Get conversation for Claude API"""
        return self.conversation_history
    
    def print_stats(self):
        """Show conversation stats"""
        print(f"\n📊 Call Stats:")
        print(f"   Total messages: {len(self.conversation_history)}")
        print(f"   Conversation turns: {len(self.conversation_history) // 2}")

# ===== PART 3: GET RESPONSE FROM CLAUDE =====
# This is where the magic happens

def get_agent_response(user_message, context):
    """
    Send user message to Claude + gym context.
    Claude reads context and generates smart response.
    """
    
    # Add user message to history
    context.add_message("user", user_message)
    
    # Call Claude API with context + history
    response = client.messages.create(
        model="claude-3-5-haiku-20241022",  # Fastest model
        max_tokens=500,  # Keep responses short
        system=GYM_CONTEXT,  # ← The gym info goes here
        messages=context.get_history()  # ← Conversation history
    )
    
    # Extract response text
    agent_response = response.content[0].text
    
    # Add agent response to history (so it remembers)
    context.add_message("assistant", agent_response)
    
    return agent_response

# ===== PART 4: MAIN CONVERSATION LOOP =====
# This simulates a phone call

def simulate_call():
    """Simulate a phone call with the gym agent"""
    
    print("🏋️ GYM AI AGENT - TEST CALL")
    print("=" * 50)
    print("Type your messages. Type 'quit' to hang up.\n")
    
    # Create conversation context
    context = SimpleCallContext()
    
    # Agent greets
    greeting = "Hey there! Thanks for calling FitPro Gym. This is Alex speaking. How can I help you get started on your fitness journey today?"
    print(f"\n🤖 Agent: {greeting}\n")
    context.add_message("assistant", greeting)
    
    # Main loop - caller can keep messaging
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() == "quit":
            print("\n🤖 Agent: Thanks for calling! Have an awesome day!")
            break
        
        if not user_input:
            continue
        
        # Get response from Claude
        print("\n⏳ Thinking...\n")
        response = get_agent_response(user_input, context)
        print(f"🤖 Agent: {response}\n")
    
    # Show statistics
    context.print_stats()

# ===== BONUS: BATCH TEST (NO INTERACTION) =====
# Run the agent through test scenarios automatically

def batch_test():
    """Test with pre-written scenarios (no user input needed)"""
    
    print("\n🏋️ BATCH TEST - Pre-written scenarios")
    print("=" * 50)
    
    # Scenario 1: Simple inquiry
    print("\n\n📞 SCENARIO 1: Customer asks about price")
    print("-" * 50)
    
    context1 = SimpleCallContext()
    
    # Agent greeting
    greeting = "Hey there! Thanks for calling FitPro Gym. This is Alex. How can I help?"
    print(f"Agent: {greeting}")
    context1.add_message("assistant", greeting)
    
    # Customer message
    caller_message = "Hi, I want to know about your membership prices"
    print(f"Caller: {caller_message}")
    response = get_agent_response(caller_message, context1)
    print(f"Agent: {response}")
    
    # Customer follow-up
    caller_message2 = "Which one is best for someone starting out?"
    print(f"Caller: {caller_message2}")
    response2 = get_agent_response(caller_message2, context1)
    print(f"Agent: {response2}")
    
    context1.print_stats()
    
    # Scenario 2: Booking
    print("\n\n📞 SCENARIO 2: Customer wants to book")
    print("-" * 50)
    
    context2 = SimpleCallContext()
    
    caller_messages = [
        "I'm interested in the Premium Annual membership",
        "Can I schedule a tour?",
        "Tomorrow at 10am works for me",
        "Sure, it's John Doe, john@example.com, 555-1234"
    ]
    
    greeting2 = "Hey! Thanks for calling FitPro Gym!"
    print(f"Agent: {greeting2}")
    context2.add_message("assistant", greeting2)
    
    for msg in caller_messages:
        print(f"Caller: {msg}")
        response = get_agent_response(msg, context2)
        print(f"Agent: {response}\n")
    
    context2.print_stats()

# ===== RUN IT =====
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Run with: python examples/simple_bot.py test
        batch_test()
    else:
        # Run with: python examples/simple_bot.py
        # Then interact with the agent
        simulate_call()

"""
LEARNING POINTS:

1. GYM_CONTEXT - This is all the factual knowledge the agent has
   If it's not in GYM_CONTEXT, the agent won't know it!

2. SimpleCallContext - This prevents forgetting
   It keeps the full conversation history
   The agent reads this to remember what was said

3. get_agent_response() - The core function
   - Takes user message
   - Adds to conversation history
   - Sends to Claude API with gym context
   - Gets response
   - Adds response to history

4. Main loop - Simulates a real call
   User types → Agent responds → Loop

NEXT STEPS:

1. Run this: python examples/simple_bot.py
   Then chat with the agent!

2. Try: python examples/simple_bot.py test
   To see pre-written test scenarios

3. Edit GYM_CONTEXT with your gym's real info
   Then test again - it will use your info!

4. Try adding more rules to GYM_CONTEXT
   Like: "If customer mentions injury, transfer to human"
   Does the agent follow your rule? (It should!)

5. Study the code - it's only 150 lines!
   This is the foundation. Everything else builds on this.
"""
