// import React, { useState } from "react";
// import api from "../api";
// import { useNavigate } from "react-router-dom";

// function Login() {
//   const [username, setUsername] = useState("");
//   const [password, setPassword] = useState("");
//   const navigate = useNavigate();

//   const handleLogin = async () => {
//     try {
//       const res = await api.post("/auth/login", { username, password });
//       localStorage.setItem("token", res.data.access_token);
//       alert("Login successful!");
//       navigate("/chat"); // redirect to Chat page
//     } catch (err) {
//       console.error("Login failed", err);
//       alert(err.response?.data?.detail || "Login failed");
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
//           onClick={handleLogin}
//           className="bg-blue-500 text-white w-full py-2"
//         >
//           Login
//         </button>
//       </div>
//     </div>
//   );
// }

// export default Login;


import React, { useState } from "react";
import api from "../api";
import { useNavigate } from "react-router-dom";
import "./Login.css"; // Import CSS file

function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleLogin = async () => {
    try {
      const res = await api.post("/auth/login", { username, password });
      localStorage.setItem("token", res.data.access_token);
      alert("Login successful!");
      navigate("/chat"); // redirect to Chat page
    } catch (err) {
      console.error("Login failed", err);
      alert(err.response?.data?.detail || "Login failed");
    }
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <h2 className="login-title">Login</h2>
        
        <input
          type="text"
          placeholder="Username"
          className="login-input"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        
        <input
          type="password"
          placeholder="Password"
          className="login-input"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        
        <button onClick={handleLogin} className="login-button">
          Login
        </button>
        
        <p className="register-text">
          Don’t have an account?{" "}
          <a href="/register" className="register-link">Register</a>
        </p>
      </div>
    </div>
  );
}

export default Login;
