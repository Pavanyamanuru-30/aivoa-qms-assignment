import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const login = createAsyncThunk('auth/login', async (credentials, thunkAPI) => {
  try {
    const params = new URLSearchParams();
    params.append('username', credentials.email);
    params.append('password', credentials.password);
    
    const response = await axios.post(`${API_URL}/token`, params);
    localStorage.setItem('token', response.data.access_token);
    return response.data;
  } catch (error) {
    return thunkAPI.rejectWithValue(error.response?.data || { detail: 'Network Error' });
  }
});

export const registerUser = createAsyncThunk('auth/register', async (userData, thunkAPI) => {
  try {
    // 1. Register
    await axios.post(`${API_URL}/register`, userData);
    
    // 2. Auto-login after registration
    const params = new URLSearchParams();
    params.append('username', userData.Email);
    params.append('password', userData.Password);
    
    const response = await axios.post(`${API_URL}/token`, params);
    localStorage.setItem('token', response.data.access_token);
    return response.data;
  } catch (error) {
    return thunkAPI.rejectWithValue(error.response?.data || { detail: 'Network Error' });
  }
});

const authSlice = createSlice({
  name: 'auth',
  initialState: {
    user: null,
    token: localStorage.getItem('token') || null,
    isLoading: false,
    error: null,
  },
  reducers: {
    logout: (state) => {
      state.user = null;
      state.token = null;
      localStorage.removeItem('token');
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(login.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(login.fulfilled, (state, action) => {
        state.isLoading = false;
        state.token = action.payload.access_token;
        state.error = null;
      })
      .addCase(login.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload ? action.payload.detail : 'Login failed';
      })
      .addCase(registerUser.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(registerUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.token = action.payload.access_token;
        state.error = null;
      })
      .addCase(registerUser.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload ? action.payload.detail : 'Registration failed';
      });
  },
});

export const { logout } = authSlice.actions;
export default authSlice.reducer;

