// import React, { useState } from "react";
// import Login from "./Login";
// import UsersList from "./UsersList";


// function App() {
//   const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));

//   return (
//     <div>
//       {loggedIn ? <UsersList /> : <Login onLogin={() => setLoggedIn(true)} />}
//     </div>
//   );
// }

// export default App;

// import React, { useState } from "react";
// import Login from "./Login";
// import Chat from "./Chat";
// import { useAuth } from "./store/auth";

// function App() {
//   const { token } = useAuth();
//   const [loggedIn, setLoggedIn] = useState(!!token);

//   return (
//     <div>
//       {loggedIn ? (
//         <Chat authToken={token} />
//       ) : (
//         <Login onLogin={() => setLoggedIn(true)} />
//       )}
//     </div>
//   );
// }

import React, { useState, useEffect } from "react";
import Login from "./Login";
import Chat from "./Chat";
import { useAuth } from "./store/auth";

function App() {
  const { token } = useAuth();
  const [loggedIn, setLoggedIn] = useState(!!token);

  // Make loggedIn reactive if token changes
  useEffect(() => {
    setLoggedIn(!!token);
  }, [token]);

  return (
    <div>
      {loggedIn ? (
        <Chat authToken={token} />
      ) : (
        <Login onLogin={() => setLoggedIn(true)} />
      )}
    </div>
  );
}

export default App;
