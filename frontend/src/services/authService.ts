import api from "@/lib/api";

interface LoginResponse {
  access_token: string;
  token_type: string;
}

interface RegisterData {
  username: string;
  email: string;
  password: string;
}

export const authService = {
  async login(email: string, password: string) {
    const body = new URLSearchParams();

    body.append("username", email);
    body.append("password", password);

    const response = await api.post<LoginResponse>("/auth/login", body, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    });

    localStorage.setItem("shiftIQ_token", response.data.access_token);

    return response.data;
  },

  async register(data: RegisterData) {
    const response = await api.post("/auth/register", data);
    return response.data;
  },

  logout() {
    localStorage.removeItem("shiftIQ_token");
  },

  isAuthenticated() {
    return Boolean(localStorage.getItem("shiftIQ_token"));
  },
};