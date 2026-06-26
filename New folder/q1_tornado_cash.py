"""
Question 1: Privacy-Preserving Transactions using Zero-Knowledge Proofs
Inspired by Tornado Cash Architecture
"""

import hashlib
import secrets
from typing import Optional


# ======================================================
# MERKLE TREE
# ======================================================

class MerkleTree:
    def __init__(self):
        self.leaves = []
        self.tree = []

    def add_leaf(self, commitment: str):
        self.leaves.append(commitment)
        self._build()

    def _hash_pair(self, left: str, right: str):
        return hashlib.sha256((left + right).encode()).hexdigest()

    def _build(self):

        if not self.leaves:
            return

        layer = self.leaves[:]

        if len(layer) % 2 != 0:
            layer.append(layer[-1])

        self.tree = [layer]

        while len(layer) > 1:

            next_layer = []

            for i in range(0, len(layer), 2):
                next_layer.append(
                    self._hash_pair(layer[i], layer[i + 1])
                )

            if len(next_layer) % 2 != 0 and len(next_layer) > 1:
                next_layer.append(next_layer[-1])

            layer = next_layer

            self.tree.append(layer)

    def root(self):

        if not self.tree:
            return None

        return self.tree[-1][0]

    def generate_proof(self, leaf_index):

        proof = []

        index = leaf_index

        for layer in self.tree[:-1]:

            if index % 2 == 0:

                sibling = index + 1

                position = "right"

            else:

                sibling = index - 1

                position = "left"

            if sibling < len(layer):

                proof.append({

                    "hash": layer[sibling],

                    "position": position

                })

            index //= 2

        return proof

    def verify_proof(self, leaf, proof, root):

        computed = leaf

        for step in proof:

            if step["position"] == "right":

                computed = self._hash_pair(
                    computed,
                    step["hash"]
                )

            else:

                computed = self._hash_pair(
                    step["hash"],
                    computed
                )

        return computed == root


# ======================================================
# ANONYMOUS TRANSACTION SYSTEM
# ======================================================

class AnonymousTransactionSystem:

    def __init__(self):

        self.commitment_pool = []

        self.used_nullifiers = set()

        self.deposit_log = []

        self.withdrawal_log = []

        self.merkle_tree = MerkleTree()

    def generate_secret(self):

        return secrets.token_hex(32)

    def create_nullifier(self, secret):

        return hashlib.sha256(
            ("nullifier:" + secret).encode()
        ).hexdigest()

    def create_commitment(self, secret, amount):

        return hashlib.sha256(
            f"{secret}:{amount}".encode()
        ).hexdigest()

    def deposit(self, user_id, amount):

        secret = self.generate_secret()

        commitment = self.create_commitment(
            secret,
            amount
        )

        nullifier = self.create_nullifier(secret)

        self.commitment_pool.append({

            "commitment": commitment,

            "amount": amount,

            "leaf_index": len(self.commitment_pool)

        })

        self.merkle_tree.add_leaf(commitment)

        note = {

            "secret": secret,

            "nullifier": nullifier,

            "commitment": commitment,

            "amount": amount,

            "leaf_index": len(self.commitment_pool)-1

        }

        self.deposit_log.append({

            "user": user_id,

            "amount": amount,

            "commitment": commitment

        })

        return note

    def generate_proof(self, note):

        challenge = secrets.token_hex(16)

        response = hashlib.sha256(

            (note["secret"] + challenge).encode()

        ).hexdigest()

        return {

            "nullifier": note["nullifier"],

            "commitment": note["commitment"],

            "amount": note["amount"],

            "merkle_proof": self.merkle_tree.generate_proof(
                note["leaf_index"]
            ),

            "merkle_root": self.merkle_tree.root(),

            "challenge": challenge,

            "response": response,

            "_internal_secret_hash":
            hashlib.sha256(
                note["secret"].encode()
            ).hexdigest()

        }    
# ==========================================
    # VERIFY PROOF
    # ==========================================

    def verify_proof(self, proof):

        # Check double spending
        if proof["nullifier"] in self.used_nullifiers:
            return {
                "valid": False,
                "reason": "Double-spend detected."
            }

        # Check commitment exists
        found = False

        for item in self.commitment_pool:

            if item["commitment"] == proof["commitment"]:
                found = True
                break

        if not found:
            return {
                "valid": False,
                "reason": "Commitment not found."
            }

        # Verify Merkle proof
        merkle_valid = self.merkle_tree.verify_proof(
            proof["commitment"],
            proof["merkle_proof"],
            proof["merkle_root"]
        )

        if not merkle_valid:
            return {
                "valid": False,
                "reason": "Invalid Merkle Proof."
            }

        return {
            "valid": True,
            "reason": "Proof Verified Successfully."
        }

    # ==========================================
    # WITHDRAW
    # ==========================================

    def withdraw(self, proof, recipient):

        result = self.verify_proof(proof)

        if not result["valid"]:

            return {

                "success": False,

                "message": result["reason"]

            }

        self.used_nullifiers.add(
            proof["nullifier"]
        )

        transaction = {

            "recipient": recipient,

            "amount": proof["amount"],

            "nullifier": proof["nullifier"][:20] + "...",

            "status": "Success"

        }

        self.withdrawal_log.append(transaction)

        return {

            "success": True,

            "message": "Withdrawal Successful",

            "transaction": transaction

        }

    # ==========================================
    # ATTACK SIMULATION
    # ==========================================

    def simulate_attack(self, note):

        fake_secret = secrets.token_hex(32)

        fake_commitment = self.create_commitment(
            fake_secret,
            note["amount"]
        )

        fake_nullifier = self.create_nullifier(
            fake_secret
        )

        fake_proof = {

            "nullifier": fake_nullifier,

            "commitment": fake_commitment,

            "amount": note["amount"],

            "merkle_proof": [],

            "merkle_root": self.merkle_tree.root(),

            "challenge": "fake",

            "response": "fake",

            "_internal_secret_hash":
            hashlib.sha256(
                fake_secret.encode()
            ).hexdigest()

        }

        result = self.verify_proof(fake_proof)

        return {

            "success": result["valid"],

            "reason": result["reason"]

        }

    # ==========================================
    # STATUS
    # ==========================================

    def pool_status(self):

        return {

            "deposits": len(self.commitment_pool),

            "withdrawals": len(self.withdrawal_log),

            "spent": len(self.used_nullifiers),

            "merkle_root": self.merkle_tree.root()

        }


# ==========================================
# DEMO
# ==========================================

def run_demo():

    system = AnonymousTransactionSystem()

    alice = system.deposit("Alice", 1)

    bob = system.deposit("Bob", 2)

    print(system.pool_status())

    proof = system.generate_proof(alice)

    print(system.withdraw(
        proof,
        "Receiver_X"
    ))

    print(system.withdraw(
        proof,
        "Receiver_Y"
    ))

    print(system.simulate_attack(bob))

    print(system.pool_status())


if __name__ == "__main__":

    run_demo()
