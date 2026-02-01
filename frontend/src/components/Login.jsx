import { useState } from 'react';
import { login } from '../services/api';

const Login = () => {
    const [creds, setCreds] = useState({ username: '', password: '' });
    const [msg, setMsg] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setMsg('Connecting...');
        try {
            await login(creds.username, creds.password);
            setMsg('Success! MVC Connected.');
        } catch { setMsg('Login Failed.'); }
    };

    return (
        <div style={{ padding: '2rem', textAlign: 'center' }}>
            <h2>Thryvv Admin</h2>
            <form onSubmit={handleSubmit}>
                <input placeholder="Username" onChange={e => setCreds({...creds, username: e.target.value})} style={{ display: 'block', margin: '10px auto', padding: '8px' }}/>
                <input type="password" placeholder="Password" onChange={e => setCreds({...creds, password: e.target.value})} style={{ display: 'block', margin: '10px auto', padding: '8px' }}/>
                <button type="submit" style={{ padding: '10px 20px' }}>Login</button>
            </form>
            <p>{msg}</p>
        </div>
    );
};
export default Login;