<script setup lang="ts">
import { computed, nextTick, reactive, ref, watch } from 'vue'

type Role = 'Super Admin' | 'Admin' | 'Staff'
type Member = { id: number; name: string; email: string; role: Role }
type Page = { count: number; results: Member[]; next: string | null; previous: string | null }
type Access = { role: Role; can_edit_roles: boolean; can_delete_roles: boolean }

const { user } = usePrimeAuth()
const page = ref(1)
const { data, status, error, refresh } = useFetch<Page>('/api/roles/', {
  query: { page },
  server: false,
  lazy: true,
})
const {
  data: access,
  error: accessError,
  refresh: refreshAccess,
} = useFetch<Access>('/api/roles/me', { server: false, lazy: true })

const editor = ref<HTMLDialogElement>()
const deleteDialog = ref<HTMLDialogElement>()
const nameInput = ref<HTMLInputElement>()
const editing = ref<number | null>(null)
const deleting = ref<Member | null>(null)
const saving = ref(false)
const formError = ref('')
const notice = ref('')
const form = reactive({ name: '', email: '', role: 'Staff' as Role })

const members = computed(() => data.value?.results || [])
const canEdit = computed(() => access.value?.can_edit_roles === true)
const canDelete = computed(() => access.value?.can_delete_roles === true)
const roles = computed<Role[]>(() => (canDelete.value ? ['Super Admin', 'Admin', 'Staff'] : ['Admin', 'Staff']))
const editable = (member: Member) => canEdit.value && (canDelete.value || member.role !== 'Super Admin')

const badgeClasses: Record<Role, string> = {
  'Super Admin': 'bg-[#fdf2f2] text-[#b51f24] border-[#f2c6c6]',
  Admin: 'bg-[#eef4fb] text-[#2e5f99] border-[#d3e2f5]',
  Staff: 'bg-[#f4f4f2] text-[#5c5c60] border-[#e4e4e0]',
}

function describeError(err: any) {
  const details = err?.data?.data
  if (typeof details === 'string') return details
  if (Array.isArray(details)) return details.join(' ')
  if (details && typeof details === 'object') {
    return Object.entries(details)
      .map(([key, value]) => `${key === 'non_field_errors' ? '' : `${key}: `}${Array.isArray(value) ? value.join(' ') : value}`)
      .join(' ')
  }
  return err?.data?.statusMessage || 'We could not save this change. Please try again.'
}

async function reload() {
  await Promise.all([refresh(), refreshAccess()])
}

async function openEditor(member?: Member) {
  editing.value = member?.id ?? null
  Object.assign(form, { name: member?.name || '', email: member?.email || '', role: member?.role || 'Staff' })
  formError.value = ''
  editor.value?.showModal()
  await nextTick()
  nameInput.value?.focus()
}

function openDelete(member: Member) {
  deleting.value = member
  formError.value = ''
  deleteDialog.value?.showModal()
}

async function save() {
  if (saving.value || !canEdit.value) return
  saving.value = true
  formError.value = ''
  try {
    await $fetch(editing.value ? `/api/roles/${editing.value}` : '/api/roles/', {
      method: editing.value ? 'PATCH' : 'POST',
      body: { name: form.name.trim(), email: form.email.trim(), role: form.role },
    })
    notice.value = editing.value ? 'Role updated.' : 'Role added.'
    editor.value?.close()
    await reload()
  } catch (err) {
    formError.value = describeError(err)
    await refreshAccess()
  } finally {
    saving.value = false
  }
}

async function remove() {
  if (saving.value || !deleting.value || !canDelete.value) return
  saving.value = true
  formError.value = ''
  try {
    await $fetch(`/api/roles/${deleting.value.id}`, { method: 'DELETE' })
    notice.value = 'Role deleted. This person now has view-only Staff access.'
    deleteDialog.value?.close()
    deleting.value = null
    if (members.value.length === 1 && page.value > 1) page.value--
    await reload()
  } catch (err) {
    formError.value = describeError(err)
    await refreshAccess()
  } finally {
    saving.value = false
  }
}

watch(access, (value) => {
  if (value && !value.can_edit_roles) editor.value?.close()
  if (value && !value.can_delete_roles) deleteDialog.value?.close()
})
</script>

<template>
  <section
    class="min-w-0 bg-white border border-[#dededc] rounded-[12px] overflow-hidden text-[#1d1918]"
    aria-label="Workspace roles"
  >
    <header class="px-4 sm:px-7 py-6 flex flex-wrap items-center justify-between gap-5">
      <div>
        <span class="block font-mono text-[10px] tracking-[1.7px] text-[#707074] uppercase">WORKSPACE ACCESS</span>
        <h2 class="flex items-center gap-2.5 my-1.5 text-[22px] sm:text-[24px] font-bold tracking-[-0.03em] text-[#1d1918]">
          Roles
          <span
            v-if="data"
            class="text-[11px] font-bold tracking-normal bg-[#f4dede] text-[#b51f24] px-2 py-1 rounded-[5px]"
          >
            {{ data.count }}
          </span>
        </h2>
        <p class="text-[13px] text-[#707074] leading-[1.6]">Name, email, and access for your team.</p>
      </div>

      <div class="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          class="inline-flex items-center justify-center gap-1.5 h-[38px] px-3.5 rounded-[6px] border border-[#dededc] bg-white text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24] hover:text-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors"
          :disabled="status === 'pending'"
          @click="reload"
        >
          Refresh
        </button>
        <button
          v-if="canEdit"
          type="button"
          class="inline-flex items-center justify-center gap-1.5 h-[38px] px-3.5 rounded-[6px] border border-[#b51f24] bg-[#b51f24] text-[12px] font-semibold text-white hover:bg-[#94171b] hover:border-[#94171b] disabled:opacity-40 disabled:cursor-default transition-colors [&_svg]:w-4 [&_svg]:h-4"
          @click="openEditor()"
        >
          <PrimeIcon name="plus" />
          Add role
        </button>
      </div>
    </header>

    <div class="px-4 sm:px-7 py-3.5 bg-[#faf9f8] border-y border-[#ecece9] flex flex-wrap items-center justify-between gap-3 text-[12px] text-[#707074]">
      <span v-if="access">
        Your role: <strong class="font-bold text-[#1d1918]">{{ access.role }}</strong>
      </span>
      <p>Super Admin: manage and delete roles · Admin: manage roles · Staff: view only</p>
    </div>

    <p
      v-if="notice"
      class="mx-4 sm:mx-7 mt-4 px-4 py-2.5 rounded-[8px] border border-[#cce6d7] bg-[#eef8f2] text-[#16794c] text-[12px] font-semibold"
      role="status"
    >
      {{ notice }}
    </p>

    <div
      v-if="error || accessError"
      class="min-h-[260px] flex flex-col items-center justify-center gap-3.5 text-center p-8"
      role="alert"
    >
      <h3 class="text-[18px] font-bold text-[#1d1918]">Roles are unavailable</h3>
      <p class="text-[13px] text-[#707074]">We could not load workspace access. Please try again.</p>
      <button
        type="button"
        class="inline-flex items-center justify-center h-[38px] px-4 rounded-[6px] border border-[#dededc] bg-white text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24]"
        @click="reload"
      >
        Try again
      </button>
    </div>

    <div
      v-else-if="status === 'pending' || status === 'idle'"
      class="min-h-[240px] flex flex-col items-center justify-center text-center p-8 text-[13px] text-[#707074]"
      role="status"
    >
      Loading roles…
    </div>

    <div
      v-else-if="!members.length"
      class="min-h-[260px] flex flex-col items-center justify-center gap-3 text-center p-8 [&_svg]:w-8 [&_svg]:h-8 [&_svg]:text-[#b51f24]"
    >
      <PrimeIcon name="users" />
      <h3 class="text-[18px] font-bold text-[#1d1918]">No roles assigned</h3>
      <p class="text-[13px] text-[#707074]">Unassigned signed-in users have view-only Staff access.</p>
    </div>

    <div v-else class="relative min-w-0 overflow-x-auto">
      <table class="mobile-record-table w-full border-collapse text-left whitespace-nowrap" aria-label="Workspace members">
        <caption class="sr-only">Workspace members and their assigned roles</caption>
        <thead>
          <tr class="font-mono text-[10px] tracking-[0.6px] text-[#707074] bg-[#fbfbfa] border-b border-[#ecece9]">
            <th scope="col" class="font-normal py-3 pr-5 pl-4 sm:pl-7">NAME</th>
            <th scope="col" class="font-normal py-3 px-5">EMAIL</th>
            <th scope="col" class="font-normal py-3 px-5">ROLE</th>
            <th v-if="canEdit" scope="col" class="font-normal py-3 pr-4 sm:pr-7 pl-5 text-right">
              <span class="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="member in members" :key="member.id" class="border-b border-[#ecece9] text-[13px]">
            <td class="record-heading py-4 pr-5 pl-4 sm:pl-7">
              <div class="flex flex-wrap md:flex-nowrap items-center gap-3">
                <span
                  class="inline-grid place-items-center w-8 h-8 rounded-full bg-[#f4dede] text-[#b51f24] text-[11px] font-bold shrink-0"
                  aria-hidden="true"
                >
                  {{
                    member.name
                      .split(' ')
                      .map((part) => part[0])
                      .slice(0, 2)
                      .join('')
                      .toUpperCase()
                  }}
                </span>
                <strong class="min-w-0 font-semibold text-[#1d1918] [overflow-wrap:anywhere]">{{ member.name }}</strong>
                <small
                  v-if="member.email.toLowerCase() === user?.email.toLowerCase()"
                  class="px-2 py-0.5 rounded-full bg-[#f4f4f2] text-[#707074] text-[10px] font-bold uppercase"
                >
                  You
                </small>
              </div>
            </td>
            <td data-label="Email" class="record-wide py-4 px-5 text-[#707074]">{{ member.email }}</td>
            <td data-label="Role" class="record-wide py-4 px-5">
              <span
                :class="[
                  'inline-flex items-center px-2.5 py-1 rounded-full border text-[11px] font-bold',
                  badgeClasses[member.role] || badgeClasses.Staff,
                ]"
              >
                {{ member.role }}
              </span>
            </td>
            <td v-if="canEdit" class="record-actions py-4 pr-4 sm:pr-7 pl-5">
              <div class="flex flex-wrap md:flex-nowrap items-center justify-end gap-2">
                <button
                  v-if="editable(member)"
                  type="button"
                  class="px-3 py-1.5 rounded-[5px] border border-[#dededc] bg-white text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24] hover:text-[#b51f24] transition-colors"
                  :aria-label="`Edit role for ${member.name}`"
                  @click="openEditor(member)"
                >
                  Edit
                </button>
                <button
                  v-if="canDelete"
                  type="button"
                  class="px-3 py-1.5 rounded-[5px] border border-[#f2c6c6] bg-[#fdf2f2] text-[12px] font-semibold text-[#b51f24] hover:bg-[#b51f24] hover:text-white transition-colors"
                  :aria-label="`Delete role for ${member.name}`"
                  @click="openDelete(member)"
                >
                  Delete
                </button>
                <span v-if="!editable(member)" class="text-[11px] font-medium text-[#707074]">
                  Super Admin access
                </span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <footer
      v-if="data && !error"
      class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 px-4 sm:px-7 py-4 text-[12px] text-[#707074]"
    >
      <p>Access is matched to the email used for Google sign-in.</p>
      <div v-if="data.next || data.previous" class="w-full sm:w-auto flex flex-wrap items-center justify-between sm:justify-start gap-2 sm:gap-3">
        <button
          type="button"
          class="px-2.5 py-1.5 border border-[#dededc] rounded-[5px] text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors"
          :disabled="!data.previous || status === 'pending'"
          @click="page--"
        >
          Previous
        </button>
        <span>Page {{ page }}</span>
        <button
          type="button"
          class="px-2.5 py-1.5 border border-[#dededc] rounded-[5px] text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors"
          :disabled="!data.next || status === 'pending'"
          @click="page++"
        >
          Next
        </button>
      </div>
    </footer>

    <dialog
      ref="editor"
      class="role-dialog m-auto w-[calc(100%_-_2rem)] max-w-[440px] max-h-[calc(100dvh_-_2rem)] overflow-y-auto overscroll-contain rounded-[14px] border border-[#dededc] bg-white p-4 sm:p-6 text-[#1d1918] [overflow-wrap:anywhere] shadow-[0_24px_60px_-20px_rgba(29,25,24,0.28)] backdrop:bg-[#1d1918]/45 backdrop:backdrop-blur-[2px]"
      aria-labelledby="role-editor-title"
      @cancel="saving && $event.preventDefault()"
    >
      <form class="flex flex-col gap-3.5" @submit.prevent="save">
        <header class="flex items-center justify-between gap-3">
          <h3 id="role-editor-title" class="text-[18px] font-bold text-[#1d1918]">
            {{ editing ? 'Edit role' : 'Add role' }}
          </h3>
          <button
            type="button"
            class="w-11 h-11 shrink-0 rounded-[6px] border border-[#dededc] text-[18px] leading-none text-[#707074] hover:text-[#1d1918] disabled:opacity-40"
            aria-label="Close"
            :disabled="saving"
            @click="editor?.close()"
          >
            ×
          </button>
        </header>

        <p class="text-[13px] text-[#707074]">Choose the access this person should have in your workspace.</p>

        <label class="flex flex-col gap-1.5 text-[12px] font-semibold text-[#1d1918]">
          Name
          <input
            ref="nameInput"
            v-model="form.name"
            required
            maxlength="200"
            autocomplete="name"
            :disabled="saving"
            class="h-[40px] px-3 rounded-[7px] border border-[#dededc] bg-white text-[13px] font-normal text-[#1d1918] disabled:opacity-60"
          />
        </label>

        <label class="flex flex-col gap-1.5 text-[12px] font-semibold text-[#1d1918]">
          Email
          <input
            v-model="form.email"
            required
            type="email"
            maxlength="254"
            autocomplete="email"
            :disabled="saving"
            class="h-[40px] px-3 rounded-[7px] border border-[#dededc] bg-white text-[13px] font-normal text-[#1d1918] disabled:opacity-60"
          />
        </label>

        <label class="flex flex-col gap-1.5 text-[12px] font-semibold text-[#1d1918]">
          Role
          <select
            v-model="form.role"
            :disabled="saving"
            class="h-[40px] px-3 rounded-[7px] border border-[#dededc] bg-white text-[13px] font-normal text-[#1d1918] disabled:opacity-60"
          >
            <option v-for="role in roles" :key="role" :value="role">{{ role }}</option>
          </select>
        </label>

        <p class="text-[12px] leading-[1.5] text-[#707074] bg-[#faf9f8] border border-[#ecece9] rounded-[8px] px-3 py-2.5">
          {{
            form.role === 'Super Admin'
              ? 'Can manage all roles, including Super Admin access, and delete role entries.'
              : form.role === 'Admin'
                ? 'Can manage Admin and Staff access. Cannot delete roles or grant Super Admin access.'
                : 'Can view workspace data. Cannot add, edit, or delete.'
          }}
        </p>

        <p
          v-if="formError"
          class="px-3 py-2 rounded-[7px] border border-[#f2c6c6] bg-[#fdf2f2] text-[#94171b] text-[12px] font-medium"
          role="alert"
        >
          {{ formError }}
        </p>

        <footer class="mt-1 flex items-center justify-end gap-2.5">
          <button
            type="button"
            class="h-[38px] px-4 rounded-[6px] border border-[#dededc] bg-white text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40"
            :disabled="saving"
            @click="editor?.close()"
          >
            Cancel
          </button>
          <button
            type="submit"
            class="h-[38px] px-4 rounded-[6px] border border-[#b51f24] bg-[#b51f24] text-[12px] font-semibold text-white hover:bg-[#94171b] disabled:opacity-40"
            :disabled="saving"
          >
            {{ saving ? 'Saving…' : 'Save role' }}
          </button>
        </footer>
      </form>
    </dialog>

    <dialog
      ref="deleteDialog"
      class="role-dialog m-auto w-[calc(100%_-_2rem)] max-w-[440px] max-h-[calc(100dvh_-_2rem)] overflow-y-auto overscroll-contain rounded-[14px] border border-[#dededc] bg-white p-4 sm:p-6 text-[#1d1918] [overflow-wrap:anywhere] shadow-[0_24px_60px_-20px_rgba(29,25,24,0.28)] backdrop:bg-[#1d1918]/45 backdrop:backdrop-blur-[2px]"
      aria-labelledby="role-delete-title"
      @cancel="saving && $event.preventDefault()"
    >
      <div class="flex flex-col gap-4">
        <header class="flex items-center justify-between gap-3">
          <h3 id="role-delete-title" class="text-[18px] font-bold text-[#1d1918]">Delete role?</h3>
          <button
            type="button"
            class="w-11 h-11 shrink-0 rounded-[6px] border border-[#dededc] text-[18px] leading-none text-[#707074] hover:text-[#1d1918] disabled:opacity-40"
            aria-label="Close"
            :disabled="saving"
            @click="deleteDialog?.close()"
          >
            ×
          </button>
        </header>

        <p class="text-[13px] leading-[1.6] text-[#707074]">
          Remove the assigned role for <strong class="text-[#1d1918]">{{ deleting?.name }}</strong>? They will have
          view-only Staff access. At least one Super Admin must remain.
        </p>

        <p
          v-if="formError"
          class="px-3 py-2 rounded-[7px] border border-[#f2c6c6] bg-[#fdf2f2] text-[#94171b] text-[12px] font-medium"
          role="alert"
        >
          {{ formError }}
        </p>

        <footer class="flex items-center justify-end gap-2.5">
          <button
            type="button"
            class="h-[38px] px-4 rounded-[6px] border border-[#dededc] bg-white text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40"
            :disabled="saving"
            autofocus
            @click="deleteDialog?.close()"
          >
            Cancel
          </button>
          <button
            type="button"
            class="h-[38px] px-4 rounded-[6px] border border-[#b51f24] bg-[#b51f24] text-[12px] font-semibold text-white hover:bg-[#94171b] disabled:opacity-40"
            :disabled="saving"
            @click="remove"
          >
            {{ saving ? 'Deleting…' : 'Delete role' }}
          </button>
        </footer>
      </div>
    </dialog>
  </section>
</template>
