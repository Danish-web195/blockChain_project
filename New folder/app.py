from flask import Flask, render_template, request, jsonify

from q1_tornado_cash import AnonymousTransactionSystem
import q2_zkp_merkle as q2

app = Flask(__name__)

# ---------------------------------------
# Global Objects
# ---------------------------------------

system = AnonymousTransactionSystem()
notes = {}

# ---------------------------------------
# Home
# ---------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# =======================================
# QUESTION 1 - DEPOSIT
# =======================================

@app.route("/api/deposit", methods=["POST"])
def deposit():

    data = request.get_json()

    user = data["user"]
    amount = float(data["amount"])

    note = system.deposit(user, amount)

    notes[user] = note

    return jsonify({
        "success": True,
        "commitment": note["commitment"],
        "nullifier": note["nullifier"],
        "merkle_root": system.merkle_tree.root(),
        "secret": note["secret"]
    })


# =======================================
# QUESTION 1 - WITHDRAW
# =======================================

@app.route("/api/withdraw", methods=["POST"])
def withdraw():

    data = request.get_json()

    user = data["user"]
    receiver = data["receiver"]

    if user not in notes:
        return jsonify({
            "success": False,
            "message": "User has not deposited."
        })

    proof = system.generate_proof(notes[user])

    result = system.withdraw(proof, receiver)

    return jsonify(result)


# =======================================
# STATUS
# =======================================

@app.route("/api/status")
def status():

    return jsonify({
        "deposits": len(system.commitment_pool),
        "nullifiers": len(system.used_nullifiers),
        "root": system.merkle_tree.root()
    })


# =======================================
# ATTACK
# =======================================

@app.route("/api/attack", methods=["POST"])
def attack():

    data = request.get_json()

    user = data["user"]

    if user not in notes:
        return jsonify({
            "success": False,
            "message": "User not found."
        })

    result = system.simulate_attack(notes[user])

    return jsonify(result)
# =======================================
# QUESTION 2 - ZERO KNOWLEDGE PROOF
# =======================================

@app.route("/api/zkp", methods=["POST"])
def zkp():

    data = request.get_json()

    pin = data["pin"]

    commitment = q2.create_commitment(pin)

    return jsonify({
        "success": True,
        "commitment": commitment
    })


@app.route("/api/zkp-test", methods=["POST"])
def zkp_test():

    result = q2.run_cheating_simulation()

    return jsonify({
        "success": True,
        "iterations": result["iterations"],
        "successful_cheats": result["successful_cheats"],
        "probability": result["probability"]
    })


# =======================================
# MERKLE TREE
# =======================================

@app.route("/api/merkle", methods=["POST"])
def merkle():

    data = request.get_json()

    deposits = data["deposits"]

    tree = q2.build_merkle_tree(deposits)

    return jsonify({
        "success": True,
        "root": tree["root"],
        "tree": tree["tree"]
    })


@app.route("/api/proof", methods=["POST"])
def proof():

    data = request.get_json()

    deposits = data["deposits"]

    index = int(data["index"])

    tree = q2.build_merkle_tree(deposits)

    merkle_proof = q2.generate_proof(tree, index)

    return jsonify({
        "success": True,
        "proof": merkle_proof
    })


@app.route("/api/verify-proof", methods=["POST"])
def verify_proof():

    data = request.get_json()

    leaf = data["leaf"]
    proof = data["proof"]
    root = data["root"]

    valid = q2.verify_proof(
        leaf,
        proof,
        root
    )

    return jsonify({
        "success": True,
        "valid": valid
    })


# =======================================
# RUN SERVER
# =======================================

if __name__ == "__main__":
    app.run(debug=True)