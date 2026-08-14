async function api(path, opts = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  });
  if (!res.ok) {
    const text = await res.text();
    let message = `${res.status} ${text}`;
    try {
      const payload = JSON.parse(text);
      if (typeof payload.detail === 'string') {
        message = payload.detail;
      } else if (Array.isArray(payload.detail)) {
        message = payload.detail[0]?.msg || text;
      } else if (payload.detail?.message) {
        message = payload.detail.message;
      }
    } catch {
      // ignore parse failure and fall back to raw text
    }
    throw new Error(message);
  }
  if (res.status === 204) return null;
  return res.json();
}

async function loadGroups() {
  const groups = await api('/groups');
  const list = document.getElementById('group-list');
  const sel = document.getElementById('contact-group');
  list.innerHTML = '';
  sel.innerHTML = '<option value="">No group</option>';
  groups.forEach(g => {
    const li = document.createElement('li');
    li.textContent = g.name;
    const btn = document.createElement('button'); btn.textContent = 'Delete';
    btn.onclick = async () => { await api(`/groups/${g.id}`, { method: 'DELETE' }); loadGroups(); loadContacts(); };
    li.appendChild(btn);
    list.appendChild(li);

    const opt = document.createElement('option'); opt.value = g.id; opt.textContent = g.name;
    sel.appendChild(opt);
  });
}

function updateContactFormMode(isEditing, contactName = '') {
  const title = document.getElementById('contact-form-title');
  const cancelBtn = document.getElementById('cancel-edit');
  const submitBtn = document.getElementById('contact-submit');

  if (isEditing) {
    title.textContent = `Edit Contact: ${contactName}`;
    cancelBtn.hidden = false;
    submitBtn.textContent = 'Update Contact';
  } else {
    title.textContent = 'Add Contact';
    cancelBtn.hidden = true;
    submitBtn.textContent = 'Add Contact';
  }
}

function resetContactForm() {
  const form = document.getElementById('contact-form');
  form.dataset.editingId = '';
  form.reset();
  updateContactFormMode(false);
}

function fillContactForm(contact) {
  document.getElementById('contact-name').value = contact.name || '';
  document.getElementById('contact-email').value = contact.email || '';
  document.getElementById('contact-phone').value = contact.phone_number || '';
  const groupSelect = document.getElementById('contact-group');
  groupSelect.value = contact.group_id ? String(contact.group_id) : '';

  const form = document.getElementById('contact-form');
  form.dataset.editingId = String(contact.id);
  updateContactFormMode(true, contact.name || '');
  form.scrollIntoView({ behavior: 'smooth', block: 'start' });
  document.getElementById('contact-name').focus();
}

async function loadContacts(search = '') {
  const params = new URLSearchParams();
  if (search) params.set('search', search);

  const query = params.toString();
  const contacts = await api(`/contacts${query ? `?${query}` : ''}`);
  const list = document.getElementById('contact-list');
  list.innerHTML = '';
  contacts.forEach(c => {
    const li = document.createElement('li');
    const left = document.createElement('div');
    left.innerHTML = `<strong>${c.name}</strong><div class="small">${c.email||''} ${c.phone_number?`• ${c.phone_number}`:''}</div>`;
    li.appendChild(left);
    const actions = document.createElement('div'); actions.className='actions';

    const edit = document.createElement('button');
    edit.textContent = 'Edit';
    edit.className = 'edit-btn';
    edit.onclick = () => fillContactForm(c);

    const del = document.createElement('button');
    del.textContent = 'Delete';
    del.className = 'delete-btn';
    del.onclick = async ()=>{ await api(`/contacts/${c.id}`, { method: 'DELETE' }); loadContacts(document.getElementById('contact-search').value.trim()); };

    actions.appendChild(edit);
    actions.appendChild(del);
    li.appendChild(actions);
    list.appendChild(li);
  });
}

document.getElementById('group-form').addEventListener('submit', async e=>{
  e.preventDefault();
  const name = document.getElementById('group-name').value.trim();
  if (!name) return;
  await api('/groups', { method: 'POST', body: JSON.stringify({ name }) });
  document.getElementById('group-name').value='';
  loadGroups();
});

document.getElementById('search-form').addEventListener('submit', async e=>{
  e.preventDefault();
  const query = document.getElementById('contact-search').value.trim();
  await loadContacts(query);
});

document.getElementById('cancel-edit').addEventListener('click', () => {
  resetContactForm();
});

document.getElementById('contact-form').addEventListener('submit', async e=>{
  e.preventDefault();
  const form = e.currentTarget;
  const contactId = form.dataset.editingId || '';
  const name = document.getElementById('contact-name').value.trim();
  const email = document.getElementById('contact-email').value.trim() || undefined;
  const phoneNumber = document.getElementById('contact-phone').value.trim();
  const groupId = document.getElementById('contact-group').value || undefined;

  if (!name || !phoneNumber) {
    alert('Name and phone number are required.');
    return;
  }

  if (phoneNumber.length > 10) {
    alert('Phone number cannot exceed 10 digits.');
    return;
  }

  if (!groupId) {
    alert('Please create and select a group before adding a contact.');
    return;
  }

  const body = {
    name,
    phone_number: phoneNumber,
    group_id: Number(groupId),
  };

  if (email) body.email = email;

  try {
    if (contactId) {
      await api(`/contacts/${contactId}`, { method: 'PATCH', body: JSON.stringify(body) });
    } else {
      await api('/contacts', { method: 'POST', body: JSON.stringify(body) });
    }

    resetContactForm();
    await loadContacts(document.getElementById('contact-search').value.trim());
  } catch (err) {
    alert(err.message || 'Failed to save contact.');
  }
});

async function init(){
  try{
    await loadGroups();
    await loadContacts();
  }catch(err){
    console.error('Init error', err);
  }
}

window.addEventListener('DOMContentLoaded', init);
