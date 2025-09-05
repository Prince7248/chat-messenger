
import React, { useEffect, useState, useRef } from "react";
import { useAuth } from "../store/auth";
import api from "../api";
import { Trash2 } from "lucide-react"; // icon for delete
import "./Chat.css";


function Chat() {
  const auth = useAuth();
  const authToken = auth.token;
  const userId = auth.user?.sub;

  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState("");
    const [isTyping, setIsTyping] = useState(false); // <-- ✅ add this
  const wsRef = useRef(null);

  // Fetch users
  useEffect(() => {
    if (!authToken) return;
    const fetchUsers = async () => {
      try {
        const res = await api.get("/messages/users", {
          headers: { Authorization: `Bearer ${authToken}` },
        });
        setUsers(res.data.filter((u) => u.id !== userId));
      } catch (err) {
        console.error(err);
      }
    };
    fetchUsers();
  }, [authToken, userId]);

  // Fetch chat history
  useEffect(() => {
    if (!selectedUser) return;
    const fetchMessages = async () => {
      try {
        const res = await api.get(`/messages/${selectedUser.id}`, {
          headers: { Authorization: `Bearer ${authToken}` },
        });
        setMessages(res.data);
      } catch (err) {
        console.error(err);
      }
    };
    fetchMessages();
  }, [selectedUser, authToken]);

  // WebSocket setup
  useEffect(() => {
    if (!authToken) return;
    const ws = new WebSocket(`ws://localhost:8000/ws?token=${authToken}`);
    wsRef.current = ws;

    ws.onopen = () => console.log("✅ WebSocket connected");

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === "message") {
        setMessages((prev) => [...prev, data]);
      }
      if (data.type === "presence") {
        setUsers((prev) =>
          prev.map((u) =>
            u.id === data.user_id ? { ...u, is_online: data.online } : u
          )
        );
      }
      if (data.type === "delete_message") {
        setMessages((prev) => prev.filter((m) => m.id !== data.message_id));
      }

      // ✅ Typing event
  if (data.type === "typing" && data.from === selectedUser?.id) {
    setIsTyping(true);
    setTimeout(() => setIsTyping(false), 2000); // 2s बाद हट जाएगा
  }
    };

    ws.onclose = () => console.log("❌ WebSocket disconnected");
    return () => ws.close();
  }, [authToken]);

  // Send message
  const handleSend = () => {
    if (!newMessage.trim() || !selectedUser) return;
    const msgData = { type: "message", to: selectedUser.id, content: newMessage };
    wsRef.current.send(JSON.stringify(msgData));
    setMessages((prev) => [
      ...prev,
      {
        ...msgData,
        sender: userId,
        receiver: selectedUser.id,
        timestamp: new Date().toISOString(),
        id: Date.now(),
      },
    ]);
    setNewMessage("");
  };

  // Delete message
  const handleDelete = async (msgId) => {
    if (!window.confirm("Delete this message?")) return;
    try {
      await api.delete(`/messages/${msgId}`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      setMessages((prev) => prev.filter((m) => m.id !== msgId));
    } catch (err) {
      alert("❌ Failed to delete message");
      console.error(err);
    }
  };

  
    
  return (
  <div className="chat-container">
    {/* Sidebar */}
    <div className="chat-sidebar">
      <h3>Users</h3>
      <ul className="overflow-y-auto flex-1">
        {users.length === 0 && <li>No users online</li>}
        {users.map((u) => (
          <li
            key={u.id}
            onClick={() => setSelectedUser(u)}
            className={`chat-user ${selectedUser?.id === u.id ? "active" : ""}`}
          >
            <div className="avatar">{u.username[0].toUpperCase()}</div>
            <span>{u.username}</span>
            <span className="ml-auto text-xs">
              {u.is_online ? "🟢" : "⚪"}
            </span>
          </li>
        ))}
      </ul>
    </div>

    {/* Chat Window */}
    <div className="chat-window">
      {selectedUser ? (
        <>
          {/* Header */}
          <div className="chat-header">
            <div className="avatar">
              {selectedUser.username[0].toUpperCase()}
            </div>
            <div className="flex flex-col">
              <span className="font-bold">{selectedUser.username}</span>
              <span>
                {selectedUser.is_online ? "Online 🟢" : "Offline ⚪"}
              </span>
            </div>
          </div>

          {/* Messages */}
          <div className="chat-messages">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`chat-message ${m.sender === userId ? "me" : "them"}`}
              >
                <p>{m.content}</p>
                <span className="chat-timestamp">
                  {new Date(m.timestamp).toLocaleTimeString()}
                </span>
              </div>
            ))}

             {/* Typing Indicator */}
            {isTyping && (
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            )}
          </div>
          

          {/* Input */}
          <div className="chat-input-area">
            <input
              type="text"
              className="chat-input"
              placeholder="Type a message..."
              value={newMessage}
              onChange={(e) => {
                setNewMessage(e.target.value);
                setIsTyping(true);
                setTimeout(() => setIsTyping(false), 2000); // stop typing after 2s
              }}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
            />
            <button className="chat-send-btn" onClick={handleSend}>
              Send
            </button>
          </div>
        </>
      ) : (
        <div className="flex-1 flex items-center justify-center text-gray-500">
          Select a user to start chatting
        </div>
      )}
    </div>
  </div>
);

}


export default Chat;




