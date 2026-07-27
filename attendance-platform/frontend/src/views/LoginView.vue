<script setup>
import { ref } from 'vue'; import { useRouter } from 'vue-router'; import { useAuthStore } from '../stores/auth';
const email=ref(''), password=ref(''), error=ref(''); const auth=useAuthStore(), router=useRouter();
async function submit(){ try{ await auth.login(email.value,password.value); router.push('/'+auth.role); }catch(e){ error.value=e.message; } }
</script><template><main class="min-h-screen bg-slate-900 flex items-center justify-center p-4"><form @submit.prevent="submit" class="bg-white rounded-3xl p-8 w-full max-w-sm"><h1 class="text-2xl font-black mb-6">Campus Attendance</h1><p v-if="error" class="bg-red-100 text-red-700 p-3 rounded-xl mb-3">{{ error }}</p><input v-model="email" class="border p-3 rounded-xl w-full mb-3" placeholder="Email"/><input v-model="password" type="password" class="border p-3 rounded-xl w-full mb-5" placeholder="Password"/><button class="bg-blue-600 text-white p-3 rounded-xl w-full font-bold">Sign in</button></form></main></template>
