import hashlib
import random

# ============================================
# ZERO KNOWLEDGE PROOF FUNCTIONS
# ============================================

SECRET_PIN = "1234"


def create_commitment(pin):
    return hashlib.sha256(pin.encode()).hexdigest()


def verify_pin(pin, commitment):
    return create_commitment(pin) == commitment


def run_cheating_simulation(iterations=100):

    real_commitment = create_commitment(SECRET_PIN)

    success = 0

    for _ in range(iterations):

        fake_pin = str(random.randint(1000, 9999))

        if create_commitment(fake_pin) == real_commitment:
            success += 1

    return {
        "iterations": iterations,
        "successful_cheats": success,
        "probability": success / iterations
    }


# ============================================
# MERKLE TREE
# ============================================

def hash_data(data):
    return hashlib.sha256(data.encode()).hexdigest()


def build_merkle_tree(deposits):

    leaves = [hash_data(x) for x in deposits]

    tree = [leaves]

    current = leaves

    while len(current) > 1:

        next_level = []

        for i in range(0, len(current), 2):

            left = current[i]

            if i + 1 < len(current):
                right = current[i + 1]
            else:
                right = left

            parent = hash_data(left + right)

            next_level.append(parent)

        tree.append(next_level)

        current = next_level

    return {
        "tree": tree,
        "root": tree[-1][0]
    }


def generate_proof(tree_data, index):

    tree = tree_data["tree"]

    proof = []

    current_index = index

    for level in tree[:-1]:

        if current_index % 2 == 0:

            sibling = current_index + 1

            direction = "right"

        else:

            sibling = current_index - 1

            direction = "left"

        if sibling >= len(level):
            sibling = current_index

        proof.append({

            "hash": level[sibling],

            "direction": direction

        })

        current_index //= 2

    return proof


def verify_proof(leaf, proof, root):

    current = hash_data(leaf)

    for step in proof:

        if step["direction"] == "right":

            current = hash_data(current + step["hash"])

        else:

            current = hash_data(step["hash"] + current)

    return current == root


# ============================================
# TERMINAL TEST
# ============================================

if __name__ == "__main__":

    print("Testing Module")

    commitment = create_commitment("1234")

    print(commitment)

    print(run_cheating_simulation())

    deposits = [
        "Coin1",
        "Coin2",
        "Coin3",
        "Coin4",
        "Coin5",
        "Coin6",
        "Coin7",
        "Coin8",
        "Coin9",
        "Coin10"
    ]

    tree = build_merkle_tree(deposits)

    print(tree["root"])

    proof = generate_proof(tree, 0)

    print(verify_proof(deposits[0], proof, tree["root"]))