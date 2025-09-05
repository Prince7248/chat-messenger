// import React, { useState } from "react";
// import api from "../api";
// import { useNavigate } from "react-router-dom";

// function Register() {
//   const [username, setUsername] = useState("");
//   const [password, setPassword] = useState("");
//   const navigate = useNavigate();

//   const handleRegister = async () => {
//     try {
//       await api.post("/auth/register", { username, password });
//       alert("Registration successful! Please login.");
//       navigate("/login");
//     } catch (err) {
//       console.error("Registration failed", err);
//       alert(err.response?.data?.detail || "Registration failed");
//     }
//   };

//   return (
//     <div className="flex items-center justify-center h-screen">
//       <div className="space-y-4 w-64">
//         <input
//           type="text"
//           placeholder="Username"
//           className="border p-2 w-full"
//           value={username}
//           onChange={(e) => setUsername(e.target.value)}
//         />
//         <input
//           type="password"
//           placeholder="Password"
//           className="border p-2 w-full"
//           value={password}
//           onChange={(e) => setPassword(e.target.value)}
//         />
//         <button
//           onClick={handleRegister}
//           className="bg-green-500 text-white w-full py-2"
//         >
//           Register
//         </button>
//       </div>
//     </div>
//   );
// }

// export default Register;


import React, { useState } from "react";
import api from "../api";
import { useNavigate } from "react-router-dom";
import "./Register.css"; // Import CSS file

function Register() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleRegister = async () => {
    try {
      await api.post("/auth/register", { username, password });
      alert("Registration successful! Please login.");
      navigate("/login");
    } catch (err) {
      console.error("Registration failed", err);
      alert(err.response?.data?.detail || "Registration failed");
    }
  };

  return (
    <div className="register-container">
      <div className="register-box">
        <h2 className="register-title">Register</h2>
        
        <input
          type="text"
          placeholder="Username"
          className="register-input"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        
        <input
          type="password"
          placeholder="Password"
          className="register-input"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        
        <button onClick={handleRegister} className="register-button">
          Register
        </button>
        
        <p className="login-text">
          Already have an account?{" "}
          <a href="/login" className="login-link">Login</a>
        </p>
      </div>
    </div>
  );
}

export default Register;
