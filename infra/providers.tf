# Sydney is primary. Melbourne holds the copies in decision 0042 (images, prompts, flags and the audit record).
# Resources pick up the mandatory tags from default_tags.
provider "aws" {
  region = var.region
  default_tags {
    tags = local.tags
  }
}

provider "aws" {
  alias  = "melbourne"
  region = "ap-southeast-4"
  default_tags {
    tags = local.tags
  }
}
