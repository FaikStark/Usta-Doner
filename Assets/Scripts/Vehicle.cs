using UnityEngine;

namespace UstaDoner
{
    public class Vehicle
    {
        public readonly Transform t;
        public readonly string title;
        public readonly bool bike;
        public float speed, heading;

        public Vehicle(Transform parent, string model, string title, Vector3 pos, float heading)
        {
            this.title = title;
            bike = model == "kurye_motoru";
            this.heading = heading;
            t = Loader.Model(parent, model, pos, heading);
        }

        public Vector3 Forward => Quaternion.Euler(0, heading, 0) * Vector3.forward;
        float HalfLength => bike ? 0.8f : 1.9f;
        float Radius => bike ? 0.35f : 0.85f;

        public bool Covers(Vector3 p, float r)
        {
            var local = Quaternion.Euler(0, -heading, 0) * (p - t.position);
            return Mathf.Abs(local.x) < Radius + r && Mathf.Abs(local.z) < HalfLength + 0.25f + r;
        }

        public void Drive(World world, float gas, float steer, float dt)
        {
            float max = bike ? 11f : 14f;
            if (gas > 0.05f) speed += (speed < 0 ? 16f : 6f) * gas * dt;
            else if (gas < -0.05f) speed += (speed > 0 ? 16f : 4f) * gas * dt;
            else speed = Mathf.MoveTowards(speed, 0, 3.5f * dt);
            speed = Mathf.Clamp(speed, -4f, max);

            float turn = steer * (bike ? 110f : 85f) * Mathf.Clamp(speed / 5f, -1f, 1f) * dt;
            float newHeading = heading + turn;
            var dir = Quaternion.Euler(0, newHeading, 0) * Vector3.forward;
            var pos = t.position + dir * speed * dt;
            if (world.CanDrive(this, pos, dir, HalfLength, Radius)) { t.position = pos; heading = newHeading; }
            else speed *= -0.25f;
            t.rotation = Quaternion.Euler(0, heading, bike ? -steer * Mathf.Clamp01(Mathf.Abs(speed) / 8f) * 18f : 0);
        }
    }
}
