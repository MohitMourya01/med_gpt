export const getToken = (): string | null => {
  return localStorage.getItem('token');
};

export const getRefreshToken = (): string | null => {
  return localStorage.getItem('refresh_token');
};

export const setTokens = (access: string, refresh: string): void => {
  localStorage.setItem('token', access);
  localStorage.setItem('refresh_token', refresh);
};

export const clearTokens = (): void => {
  localStorage.removeItem('token');
  localStorage.removeItem('refresh_token');
};

export const isAuthenticated = (): boolean => {
  return !!getToken();
};
