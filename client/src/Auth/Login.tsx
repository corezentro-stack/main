import { useMutation } from '@apollo/react-hooks';
import { useState } from "react";
import { LOGIN_USER } from "../services/Mutation";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [loginUser, { data, loading, error }] = useMutation(LOGIN_USER);

  const handleSubmit = async (e:any) => {
    e.preventDefault();
    const res = await loginUser({ variables: { username, password } });
    if (res.data.loginUser.success) {
      localStorage.setItem("accessToken", res.data.loginUser.accessToken);
      localStorage.setItem("refreshToken", res.data.loginUser.refreshToken);
    }
  };

  return (
    <div>
      <h2>Login</h2>
      <form onSubmit={handleSubmit}>
        <input placeholder="Username" value={username} onChange={e => setUsername(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} />
        <button type="submit">Login</button>
      </form>

      {loading && <p>Loading...</p>}
      {data && <p>{data.loginUser.message}</p>}
      {error && <p>{error.message}</p>}
    </div>
  );
}
