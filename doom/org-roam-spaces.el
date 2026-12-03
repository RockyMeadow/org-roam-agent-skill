;;; org-roam-spaces.el --- switch between org-roam spaces -*- lexical-binding: t; -*-

;; Reads the same config as the Claude Code skill. In Doom: add
;; (package! org-roam-ui) to packages.el, enable (org +roam), then
;; (load! "path/to/org-roam-spaces") from config.el.

(require 'json)

(defvar my/org-roam-spaces-file "~/.config/claude-org-roam/spaces.json")

(defun my/org-roam--spaces ()
  "Return the configured spaces as an alist of (NAME . PROPERTIES)."
  (let ((json-object-type 'alist)
        (json-key-type 'string))
    (cdr (assoc "spaces" (json-read-file (expand-file-name my/org-roam-spaces-file))))))

(defun my/org-roam-switch (name)
  "Make org-roam, and the org-roam-ui graph, use the space NAME."
  (interactive
   (list (completing-read "Org-roam space: " (mapcar #'car (my/org-roam--spaces)) nil t)))
  (require 'org-roam)
  (let ((space (cdr (assoc name (my/org-roam--spaces)))))
    (setq org-roam-directory (file-truename (cdr (assoc "notes" space)))
          org-roam-db-location (expand-file-name (cdr (assoc "db" space)))))
  (org-roam-db-sync)
  (when (and (bound-and-true-p org-roam-ui-mode)
             (bound-and-true-p org-roam-ui-ws-socket))
    (ignore-errors (org-roam-ui--send-graphdata)))
  (message "org-roam space: %s" name))

(provide 'org-roam-spaces)
;;; org-roam-spaces.el ends here
