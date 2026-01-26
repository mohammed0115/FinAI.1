import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAuthStore = create(
  persist(
    (set) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      
      setAuth: (token, user) => set({
        token,
        user,
        isAuthenticated: true,
      }),
      
      logout: () => {
        localStorage.removeItem('erp_token');
        localStorage.removeItem('erp_user');
        set({
          token: null,
          user: null,
          isAuthenticated: false,
        });
      },
      
      updateUser: (userData) => set((state) => ({
        user: { ...state.user, ...userData },
      })),
    }),
    {
      name: 'erp-auth',
      partialize: (state) => ({
        token: state.token,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);
