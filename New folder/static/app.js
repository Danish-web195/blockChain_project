// ==============================
// Show Selected Section
// ==============================

function showSection(section){

    document.getElementById("q1").style.display="none";
    document.getElementById("zkp").style.display="none";
    document.getElementById("merkle").style.display="none";

    document.getElementById(section).style.display="block";

}


// ======================================
// QUESTION 1
// ======================================

async function deposit(){

    const user=document.getElementById("user").value;

    const amount=document.getElementById("amount").value;

    const response=await fetch("/api/deposit",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            user:user,

            amount:amount

        })

    });

    const data=await response.json();

    document.getElementById("output").textContent=
    JSON.stringify(data,null,4);

}


async function withdraw(){

    const user=document.getElementById("user").value;

    const receiver=document.getElementById("receiver").value;

    const response=await fetch("/api/withdraw",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            user:user,

            receiver:receiver

        })

    });

    const data=await response.json();

    document.getElementById("output").textContent=
    JSON.stringify(data,null,4);

}


async function attack(){

    const user=document.getElementById("user").value;

    const response=await fetch("/api/attack",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            user:user

        })

    });

    const data=await response.json();

    document.getElementById("output").textContent=
    JSON.stringify(data,null,4);

}



// ======================================
// QUESTION 2
// ======================================

async function generateCommitment(){

    const pin=document.getElementById("pin").value;

    const response=await fetch("/api/zkp",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            pin:pin

        })

    });

    const data=await response.json();

    document.getElementById("zkpOutput").textContent=
    JSON.stringify(data,null,4);

}



async function runSimulation(){

    const response=await fetch("/api/zkp-test",{

        method:"POST"

    });

    const data=await response.json();

    document.getElementById("zkpOutput").textContent=
    JSON.stringify(data,null,4);

}



// ======================================
// MERKLE TREE
// ======================================

async function buildTree(){

    const deposits=document.getElementById("deposits")
    .value
    .split("\n")
    .filter(x=>x.trim()!="");

    const response=await fetch("/api/merkle",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            deposits:deposits

        })

    });

    const data=await response.json();

    document.getElementById("merkleOutput").textContent=
    JSON.stringify(data,null,4);

}



async function generateProof(){

    const deposits=document.getElementById("deposits")
    .value
    .split("\n")
    .filter(x=>x.trim()!="");

    const index=document.getElementById("leafIndex").value;

    const response=await fetch("/api/proof",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            deposits:deposits,

            index:index

        })

    });

    const data=await response.json();

    document.getElementById("merkleOutput").textContent=
    JSON.stringify(data,null,4);

}