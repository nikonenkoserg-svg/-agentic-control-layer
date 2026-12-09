import sys
sys.path.append("/workspace/artifacts/control_layer")

from revocation import RevocationStatus, record_user_revocation, gate_observes_revocation, channel_confirms_revocation

def run():
    print("=== Revocation fixation visibility ===\n")
    st = RevocationStatus()
    print("Initial:     ", st.as_string())

    st = record_user_revocation(st)
    print("After user:  ", st.as_string())

    st = gate_observes_revocation(st)
    print("After gate:  ", st.as_string())

    st = channel_confirms_revocation(st)
    print("After channel:", st.as_string())
    print("Fully fixed? ", st.fully_fixed)

if __name__ == "__main__":
    run()
