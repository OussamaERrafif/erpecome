import { DefaultSession, DefaultUser } from "next-auth"
import { JWT, DefaultJWT } from "next-auth/jwt"

declare module "next-auth" {
  interface Session {
    accessToken?: string
    refreshToken?: string
    user: {
      id: string
      email: string
      first_name: string
      last_name: string
      is_active: boolean
      is_verified: boolean
      profile_image_url?: string
    } & DefaultSession["user"]
  }

  interface User extends DefaultUser {
    accessToken?: string
    refreshToken?: string
    user?: {
      id: string
      email: string
      first_name: string
      last_name: string
      is_active: boolean
      is_verified: boolean
      profile_image_url?: string
    }
  }
}

declare module "next-auth/jwt" {
  interface JWT extends DefaultJWT {
    accessToken?: string
    refreshToken?: string
    user?: {
      id: string
      email: string
      first_name: string
      last_name: string
      is_active: boolean
      is_verified: boolean
      profile_image_url?: string
    }
  }
}
