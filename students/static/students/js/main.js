/* ==========================================================================
   Student Management System - Main Interactive JavaScript
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  // Mobile Sidebar Toggle
  const toggleBtn = document.getElementById('toggleSidebarBtn');
  const sidebar = document.querySelector('.sidebar');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('show');
    });

    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768 && 
          !sidebar.contains(e.target) && 
          !toggleBtn.contains(e.target) && 
          sidebar.classList.contains('show')) {
        sidebar.classList.remove('show');
      }
    });
  }

  // Toast Auto-Dismissal
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.opacity = '0';
      alert.style.transform = 'translateX(100%)';
      alert.style.transition = 'all 0.4s ease';
      setTimeout(() => alert.remove(), 400);
    }, 4000);
  });

  // Delete Modal Setup
  const modalOverlay = document.getElementById('deleteModalOverlay');
  const modalStudentName = document.getElementById('modalStudentName');
  const deleteForm = document.getElementById('modalDeleteForm');
  const cancelBtn = document.getElementById('modalCancelBtn');

  window.openDeleteModal = function(id, name) {
    if (modalOverlay && deleteForm && modalStudentName) {
      modalStudentName.textContent = name;
      deleteForm.action = `/delete/${id}/`;
      modalOverlay.classList.add('active');
    }
  };

  if (cancelBtn && modalOverlay) {
    cancelBtn.addEventListener('click', () => {
      modalOverlay.classList.remove('active');
    });

    modalOverlay.addEventListener('click', (e) => {
      if (e.target === modalOverlay) {
        modalOverlay.classList.remove('active');
      }
    });
  }

  // Quick Add Student Modal Setup
  const quickAddOverlay = document.getElementById('quickAddModalOverlay');
  const openQuickAddBtn = document.getElementById('openQuickAddBtn');
  const closeQuickAddBtn = document.getElementById('closeQuickAddBtn');

  if (openQuickAddBtn && quickAddOverlay) {
    openQuickAddBtn.addEventListener('click', (e) => {
      e.preventDefault();
      quickAddOverlay.classList.add('active');
    });
  }

  if (closeQuickAddBtn && quickAddOverlay) {
    closeQuickAddBtn.addEventListener('click', () => {
      quickAddOverlay.classList.remove('active');
    });

    quickAddOverlay.addEventListener('click', (e) => {
      if (e.target === quickAddOverlay) {
        quickAddOverlay.classList.remove('active');
      }
    });
  }
});
