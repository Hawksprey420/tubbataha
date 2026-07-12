import {
  Banknote,
  Calendar,
  GraduationCap,
  LayoutDashboard,
  type LucideIcon,
  MessageSquare,
  ReceiptText,
  School,
  Shield,
  Users,
} from "lucide-react";

import { ADMIN_ROLES, type Role } from "@/lib/rbac";

export type NavBadge = "new" | "soon";

export interface NavSubItem {
  id: string;
  title: string;
  url: string;
  icon?: LucideIcon;
  badge?: NavBadge;
  disabled?: boolean;
  newTab?: boolean;
}

interface NavItemBase {
  id: string;
  title: string;
  icon?: LucideIcon;
  badge?: NavBadge;
  disabled?: boolean;
  newTab?: boolean;
  /** Roles allowed to see this item. Omit to show to every authenticated role. */
  allowedRoles?: Role[];
}

export interface NavMainLinkItem extends NavItemBase {
  url: string;
  subItems?: never;
}

export interface NavMainParentItem extends NavItemBase {
  subItems: NavSubItem[];
}

export type NavMainItem = NavMainLinkItem | NavMainParentItem;

export interface NavGroup {
  id: number;
  label?: string;
  items: NavMainItem[];
}

export const sidebarItems: NavGroup[] = [
  {
    id: 1,
    label: "Overview",
    items: [
      {
        id: "dashboard",
        title: "Dashboard",
        url: "/dashboard/default",
        icon: LayoutDashboard,
      },
      {
        id: "curriculum",
        title: "Curriculum",
        url: "/dashboard/academy",
        icon: GraduationCap,
      },
      {
        id: "calendar",
        title: "Calendar",
        url: "/dashboard/calendar",
        icon: Calendar,
      },
    ],
  },
  {
    id: 2,
    label: "Student",
    items: [
      {
        id: "enroll",
        title: "Enroll",
        url: "/dashboard/enroll",
        icon: Users,
      },
      {
        id: "grades",
        title: "Grades",
        url: "/dashboard/grades",
        icon: ReceiptText,
      },
      {
        id: "payments",
        title: "Payments",
        url: "/dashboard/payments",
        icon: Banknote,
      },
      {
        id: "classroom",
        title: "Classroom",
        url: "/dashboard/classroom",
        icon: School,
      },
      {
        id: "chat",
        title: "Mynah Chat",
        url: "/dashboard/chat",
        icon: MessageSquare,
      },
    ],
  },
  {
    id: 3,
    label: "Administration",
    items: [
      {
        id: "admin",
        title: "Admin",
        url: "/dashboard/admin",
        icon: Shield,
        allowedRoles: ADMIN_ROLES,
      },
    ],
  },
];
