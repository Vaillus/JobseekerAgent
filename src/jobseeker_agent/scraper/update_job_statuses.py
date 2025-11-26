import json
from jobseeker_agent.scraper.extract_job_details import extract_job_details
from jobseeker_agent.scraper.job_manager import load_raw_jobs, save_raw_jobs
from tqdm import tqdm

def update_job_statuses(status_callback=None):
    """
    Parses all job offers from raw_jobs.json, checks their status, and updates
    the status to "Closed" if the job is no longer available.
    
    Args:
        status_callback: Optional callback function(current, total) for progress updates
    """
    raw_jobs = load_raw_jobs()
    
    # Filter out jobs already marked as Closed to avoid unnecessary checks
    jobs_to_check = [job for job in raw_jobs if job.get('status') != 'Closed']
    total_jobs = len(jobs_to_check)
    
    # Create a map of job IDs to indices for fast updates in the main list
    job_indices = {job['id']: i for i, job in enumerate(raw_jobs)}
    
    jobs_updated_count = 0

    print(f"Starting job status update for {total_jobs} jobs (skipping {len(raw_jobs) - total_jobs} already closed)...")

    for i, job in enumerate(tqdm(jobs_to_check, desc="Analyzing jobs"), 1):
        if status_callback:
            status_callback(i, total_jobs)
            
        job_link = job.get('job_link')
        original_status = job.get('status')

        if not job_link:
            continue

        analysis_result = extract_job_details(job_link)

        is_closed = not analysis_result or analysis_result.get('status') == 'Closed'

        if is_closed and original_status != 'Closed':
            # Update the job in the main list
            idx = job_indices.get(job['id'])
            if idx is not None:
                raw_jobs[idx]['status'] = 'Closed'
                # Save immediately to persist the change incrementally
                save_raw_jobs(raw_jobs)
            
            jobs_updated_count += 1
            if not analysis_result:
                print(f"Updating job {job.get('id')} to 'Closed' because its page could not be accessed: {job.get('title')}")
            else:
                print(f"Updating job {job.get('id')} to 'Closed': {job.get('title')}")

    print("\nUpdate process finished.")
    print(f"Total jobs updated to 'Closed': {jobs_updated_count}")
    print(f"Total jobs processed: {len(jobs_to_check)}")
    
    return jobs_updated_count

if __name__ == "__main__":
    update_job_statuses()
