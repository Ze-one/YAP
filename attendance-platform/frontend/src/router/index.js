import { createRouter, createWebHistory } from 'vue-router';
import LoginView from '../views/LoginView.vue'; import StudentDashboard from '../views/StudentDashboard.vue'; import LecturerDashboard from '../views/LecturerDashboard.vue'; import AdminDashboard from '../views/AdminDashboard.vue';
export default createRouter({ history:createWebHistory(), routes:[{path:'/',component:LoginView},{path:'/student',component:StudentDashboard},{path:'/lecturer',component:LecturerDashboard},{path:'/admin',component:AdminDashboard}] });
