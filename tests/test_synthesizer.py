from app.nodes import analytics_node, policy_node, synthesizer_node

# Analytics branch
a_state = {"question": "Which categories have maverick spend?"}
a_state.update(analytics_node(a_state))
a_state.update({"route": "analytics"})
a_out = synthesizer_node(a_state)

print("=== ANALYTICS BRIEF ===")
print(a_out.get("final_answer", "(no answer)"))
print("error:", a_out.get("error"))

# Policy branch
p_state = {"question": "What is the purchase order approval limit?"}
p_state.update(policy_node(p_state))
p_state.update({"route": "policy"})
p_out = synthesizer_node(p_state)

print("\n=== POLICY BRIEF ===")
print(p_out.get("final_answer", "(no answer)"))
print("error:", p_out.get("error"))