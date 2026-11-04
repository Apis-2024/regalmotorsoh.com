import { useForm } from '@inertiajs/vue3';

export const newSubmissionId = () => crypto.randomUUID();

export const useLeadForm = (fields) => {
    const form = useForm({ ...fields, submission_id: newSubmissionId(), website: '' });
    const post = form.post.bind(form);
    form.post = (url, options = {}) => {
        if (form.processing) return;
        post(url, { ...options, onSuccess: (page) => {
            options.onSuccess?.(page);
            form.submission_id = newSubmissionId();
            form.defaults('submission_id', form.submission_id);
        } });
    };
    return form;
};
