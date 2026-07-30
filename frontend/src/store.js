import { configureStore } from '@reduxjs/toolkit';
import authReducer from './features/authSlice';
import complaintsReducer from './features/complaintsSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
    complaints: complaintsReducer,
  },
});
